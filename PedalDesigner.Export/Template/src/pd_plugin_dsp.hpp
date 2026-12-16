// pd_plugin_dsp.hpp - the plug-in's per-block DSP, with no iPlug2 dependency (plan/DECISIONS.md D-003, "Plug-in audio
// path"). ProcessBlock only calls this; pd_engine_render and pd_engine_bench call the same code, so the parity tests
// exercise the plug-in's own path.
//
// What it does: takes host-normalised parameter values and the host rate; converts them (pot: wiper = value; switch:
// position = round(value x (positions - 1))); moves the controls with the engine's ramps; averages a two-channel input to
// mono as 0.5 x (L + R) (a mono bus is used as is); sets flush-to-zero and denormals-are-zero for the block's duration;
// and recovers from a non-finite output or state by resetting to the export-time DC state, outputting zeros for that
// block and starting the fade-in. At a rate the exporter has no engine for, the input passes through unchanged.
// Nothing here allocates or locks after construction. setHostValue may be called from any thread while process runs: it only
// stores into an atomic, and process applies the stored values at the start of its block (the plug-in reads iPlug2's
// parameter values there, and the harness and the bench call it between blocks).
#pragma once

#include <atomic>
#include <cmath>
#include <memory>
#include <vector>

#include "Engine.hpp"
#include "pd_runtime.hpp"

#if defined(__SSE2__) || defined(_M_X64) || defined(_M_AMD64)
#include <xmmintrin.h>
#define PD_HAVE_MXCSR 1
#endif

namespace pd {

class PdDsp {
 public:
  // The plug-in's ramps, in milliseconds (SchematicProcessorOptions' defaults).
  static constexpr double kPotRampMilliseconds = 5;
  static constexpr double kSwitchRampMilliseconds = 5;
  static constexpr double kFadeSeconds = 0.2;

  // Selects the engine for `rate`, at the export-time DC state, with `hostValues` (kParamCount normalised values, or null
  // for the exported defaults) written unramped into the controls. It does not start the fade.
  PdDsp(double rate, const double* hostValues) {
    for (int i = 0; i < pdgen::kRateCount; ++i) engines_[i].reset(pdgen::createEngine(pdgen::kRates[i]));
    const std::size_t count = static_cast<std::size_t>(pdgen::kParamCount > 0 ? pdgen::kParamCount : 1);
    host_.assign(count, 0.0);
    pending_.reset(new std::atomic<double>[count]);
    for (std::size_t k = 0; k < count; ++k) pending_[k].store(0.0, std::memory_order_relaxed);
    wipes_.assign(static_cast<std::size_t>(pdgen::kPotCount > 0 ? pdgen::kPotCount : 1), 0.0);
    positions_.assign(static_cast<std::size_t>(pdgen::kParamCount - pdgen::kPotCount > 0 ? pdgen::kParamCount - pdgen::kPotCount : 1), 0);
    block_.assign(static_cast<std::size_t>(Engine::kChunk), 0.0);
    reset(rate, hostValues);
  }

  PdDsp(const PdDsp&) = delete;
  PdDsp& operator=(const PdDsp&) = delete;

  // Selects the engine for the rate, restores its DC state, history and scratch, and writes the converted host values into
  // the parameters and ramp state (ramps at their targets). It never starts the fade.
  void reset(double rate, const double* hostValues) {
    rate_ = rate;
    active_ = nullptr;
    for (int i = 0; i < pdgen::kRateCount; ++i)
      if (std::fabs(rate - pdgen::kRates[i]) < 0.5) active_ = engines_[i].get();
    for (int k = 0; k < pdgen::kParamCount; ++k) {
      const std::size_t i = static_cast<std::size_t>(k);
      host_[i] = hostValues != nullptr && !std::isnan(hostValues[k]) ? clamp01(hostValues[k]) : pdgen::kParamDefault[k];
      pending_[i].store(host_[i], std::memory_order_relaxed);
    }
    fadeLeft_ = fadeTotal_ = 0;
    if (active_ == nullptr) return;
    active_->setRamps(potRamp_, switchRamp_);
    active_->reset();
#ifndef PD_TEST_NO_WRITEBACK  // a test build can leave the write-back out, to show the reset test catches its absence
    applyHostValuesAtOnce();
#endif
  }

  // The 200 ms output fade-in after a reset or a state restore.
  void startFade() {
    fadeTotal_ = active_ != nullptr ? static_cast<long>(std::nearbyint(kFadeSeconds * rate_)) : 0;
    fadeLeft_ = fadeTotal_;
  }

  // The ramps of the engine in use (the plug-in's are the defaults; the headless harness sets its own).
  void setRampsMilliseconds(double pot, double sw) {
    potRamp_ = pot;
    switchRamp_ = sw;
    if (active_ != nullptr) active_->setRamps(pot, sw);
  }

#ifdef PD_TESTING
  // Test hook: the state a reset is meant to leave (plan/PLAN.md S-010 action 2a).
  struct DebugState {
    std::vector<double> host, parameterValues, potCurrent, potRampTarget;
    std::vector<int> switchApplied;
    Engine::WriteCounters writes;
  };
  DebugState debugState() const {
    DebugState d;
    d.host = host_;
    if (active_ == nullptr) return d;
    for (int i = 0; i < active_->parameterCount(); ++i) d.parameterValues.push_back(active_->parameterValue(i));
    for (int k = 0; k < active_->potCount(); ++k) {
      d.potCurrent.push_back(active_->potCurrent(k));
      d.potRampTarget.push_back(active_->potRampTarget(k));
    }
    for (int k = 0; k < active_->switchCount(); ++k) d.switchApplied.push_back(active_->switchApplied(k));
    d.writes = active_->writes();
    return d;
  }
#endif

  bool supported() const { return active_ != nullptr; }
  double rate() const { return rate_; }
  long recoveries() const { return recoveries_; }
  long cappedSteps() const { return active_ != nullptr ? active_->cappedSteps() : 0; }

  // Parameter `id` (0..kParamCount-1) to a host-normalised value, from the next block on. Any thread.
  // A NaN is ignored (the parameter keeps its value); an infinite or out-of-range value is clamped to 0..1.
  void setHostValue(int id, double normalised) {
    if (std::isnan(normalised)) return;
    pending_[static_cast<std::size_t>(id)].store(clamp01(normalised), std::memory_order_relaxed);
  }

  // Processes `count` samples: `right` is null for a mono bus. Output is mono; the caller copies it to each output channel.
  void process(const double* left, const double* right, double* out, int count) {
    if (active_ == nullptr) {
      for (int n = 0; n < count; ++n) out[n] = right != nullptr ? 0.5 * (left[n] + right[n]) : left[n];
      return;
    }
    takePendingValues();
#ifdef PD_HAVE_MXCSR
    const unsigned int saved = _mm_getcsr();
    _mm_setcsr(saved | 0x8040u);  // flush-to-zero (bit 15) and denormals-are-zero (bit 6)
#endif
    for (int start = 0; start < count;) {
      const int n = count - start < Engine::kChunk ? count - start : Engine::kChunk;
      double* mono = block_.data();
      if (right != nullptr)
        for (int i = 0; i < n; ++i) mono[i] = 0.5 * (left[start + i] + right[start + i]);
      else
        for (int i = 0; i < n; ++i) mono[i] = left[start + i];
      active_->process(mono, out + start, n);
      bool ok = active_->finite();
      for (int i = 0; ok && i < n; ++i) ok = std::isfinite(out[start + i]);
      if (!ok) {
        ++recoveries_;
        for (int i = 0; i < n; ++i) out[start + i] = 0;
        reset(rate_, host_.data());
        startFade();
      } else if (fadeLeft_ > 0) {
        for (int i = 0; i < n; ++i) {
          if (fadeLeft_ > 0) {
            out[start + i] *= static_cast<double>(fadeTotal_ - fadeLeft_) / static_cast<double>(fadeTotal_);
            --fadeLeft_;
          }
        }
      }
      start += n;
    }
#ifdef PD_HAVE_MXCSR
    _mm_setcsr(saved);
#endif
  }

 private:
  // NaN compares false both ways, so it is turned into 0 here as a last line; callers drop it before this.
  static double clamp01(double v) { return v >= 0 ? (v > 1 ? 1 : v) : 0; }

  static int position(int id, double normalised) {
    const int positions = pdgen::kParamPositions[id];
    return static_cast<int>(std::floor(normalised * (positions - 1) + 0.5));
  }

  // At the start of a block: the values stored since the last one reach the engine's controls.
  void takePendingValues() {
    for (int id = 0; id < pdgen::kParamCount; ++id) {
      const std::size_t i = static_cast<std::size_t>(id);
      const double v = pending_[i].load(std::memory_order_relaxed);
      if (v == host_[i]) continue;
      host_[i] = v;
      if (id < pdgen::kPotCount)
        active_->setPot(id, v);
      else
        active_->setSwitch(id - pdgen::kPotCount, position(id, v));
    }
  }

  void applyHostValuesAtOnce() {
    for (int k = 0; k < pdgen::kPotCount; ++k) wipes_[static_cast<std::size_t>(k)] = host_[static_cast<std::size_t>(k)];
    for (int k = pdgen::kPotCount; k < pdgen::kParamCount; ++k)
      positions_[static_cast<std::size_t>(k - pdgen::kPotCount)] = position(k, host_[static_cast<std::size_t>(k)]);
    active_->setControlsAt(wipes_.data(), positions_.data());
  }

  std::unique_ptr<Engine> engines_[pdgen::kRateCount];
  Engine* active_ = nullptr;
  double rate_ = 0;
  double potRamp_ = kPotRampMilliseconds, switchRamp_ = kSwitchRampMilliseconds;
  std::unique_ptr<std::atomic<double>[]> pending_;
  std::vector<double> host_, block_, wipes_;
  std::vector<int> positions_;
  long fadeLeft_ = 0, fadeTotal_ = 0;
  long recoveries_ = 0;
};

}  // namespace pd
