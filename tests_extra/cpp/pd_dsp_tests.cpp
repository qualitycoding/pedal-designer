// pd_dsp_tests - checks of the exported plug-in DSP (pd_plugin_dsp.hpp over the generated Engine.cpp) that the frozen suite
// cannot reach (plan/PLAN.md S-010 action 2a). Built by tests_extra/test_export_runtime.py with -DPD_TESTING, with the export's
// src folder on the include path. Usage: pd_dsp_tests <mode>; modes: sp3t, threads, reset, instances, asan, hostile.
// Exit 0 when every check passed (one summary line on standard output), 1 with the reason on standard error otherwise.
#include <atomic>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <limits>
#include <string>
#include <thread>
#include <vector>

#include "Engine.hpp"
#include "pd_plugin_dsp.hpp"

namespace {

const double kPi = 3.14159265358979323846;

[[noreturn]] void fail(const std::string& why) {
  std::fprintf(stderr, "FAIL: %s\n", why.c_str());
  std::exit(1);
}

void check(bool ok, const std::string& why) {
  if (!ok) fail(why);
}

double signal(long n, double rate) {
  return 0.3 * std::sin(2 * kPi * 110.0 * n / rate) + 0.1 * std::sin(2 * kPi * 330.0 * n / rate);
}

int expectedPosition(int id, double normalised) {
  return static_cast<int>(std::floor(normalised * (pdgen::kParamPositions[id] - 1) + 0.5));
}

// Non-default host values: each is far from the export's default, so a reset that falls back to the default shows.
std::vector<double> otherValues(bool mirrored) {
  std::vector<double> v(static_cast<std::size_t>(pdgen::kParamCount > 0 ? pdgen::kParamCount : 1), 0.0);
  for (int id = 0; id < pdgen::kParamCount; ++id) {
    const double d = pdgen::kParamDefault[id];
    double value = d < 0.5 ? 0.85 : 0.15;
    if (mirrored) value = d < 0.5 ? 0.7 : 0.3;
    v[static_cast<std::size_t>(id)] = value;
  }
  return v;
}

#ifdef PD_TESTING
int sp3t() {
  int sw = -1;
  for (int id = pdgen::kPotCount; id < pdgen::kParamCount; ++id)
    if (pdgen::kParamPositions[id] == 3) sw = id;
  check(sw >= 0, "the design has no three-position switch");
  const double hosts[] = {0.0, 0.5, 1.0, 0.24, 0.26, 0.74, 0.76};
  const int wanted[] = {0, 1, 2, 0, 1, 1, 2};
  for (int i = 0; i < 7; ++i) {
    pd::PdDsp dsp(48000, nullptr);
    dsp.setHostValue(sw, hosts[i]);
    std::vector<double> zeros(64, 0.0), out(64, 0.0);
    dsp.process(zeros.data(), nullptr, out.data(), 64);
    const auto state = dsp.debugState();
    const int got = state.switchApplied[static_cast<std::size_t>(sw - pdgen::kPotCount)];
    check(got == wanted[i], "host value " + std::to_string(hosts[i]) + " gave position " + std::to_string(got) + ", wanted " + std::to_string(wanted[i]));
    check(expectedPosition(sw, hosts[i]) == wanted[i], "the test's own mapping disagrees");
  }
  std::puts("sp3t: host values 0, 0.5, 1 give positions 0, 1, 2");
  return 0;
}

int threads() {
  pd::PdDsp dsp(48000, nullptr);
  std::atomic<bool> done{false};
  std::thread setter([&] {
    for (int i = 0; i < 1000; ++i)
    {
      for (int id = 0; id < pdgen::kParamCount; ++id) dsp.setHostValue(id, (i + id) % 2 == 0 ? 0.2 : 0.9);
      std::this_thread::sleep_for(std::chrono::microseconds(50));  // spread the 1,000 rounds over the blocks being processed
    }
    done.store(true);
  });
  std::vector<double> in(64), out(64);
  long blocks = 0;
  bool finite = true;
  while (!done.load() || blocks < 200) {
    for (int n = 0; n < 64; ++n) in[static_cast<std::size_t>(n)] = signal(blocks * 64 + n, 48000);
    dsp.process(in.data(), nullptr, out.data(), 64);
    for (double v : out) finite = finite && std::isfinite(v);
    ++blocks;
  }
  setter.join();
  check(finite, "the output was not finite while parameters were set from another thread");
  check(dsp.recoveries() == 0, "a recovery happened");
  std::printf("threads: 1000 rounds of parameter changes against %ld blocks, output finite\n", blocks);
  return 0;
}

void checkStateMatches(const pd::PdDsp& dsp, double rate, const std::vector<double>& values, const char* when) {
  const auto state = dsp.debugState();
  pd::PdDsp direct(rate, values.data());
  const auto expected = direct.debugState();
  for (int k = 0; k < pdgen::kPotCount; ++k) {
    const std::size_t i = static_cast<std::size_t>(k);
    check(state.potCurrent[i] == values[i], std::string(when) + ": pot " + std::to_string(k) + " is not at the host value");
    check(state.potRampTarget[i] == values[i], std::string(when) + ": pot " + std::to_string(k) + " ramp target is not the host value");
  }
  for (int k = pdgen::kPotCount; k < pdgen::kParamCount; ++k)
    check(state.switchApplied[static_cast<std::size_t>(k - pdgen::kPotCount)] == expectedPosition(k, values[static_cast<std::size_t>(k)]),
          std::string(when) + ": switch " + std::to_string(k) + " is not at the host value");
  check(state.parameterValues.size() == expected.parameterValues.size(), std::string(when) + ": parameter count differs");
  for (std::size_t i = 0; i < state.parameterValues.size(); ++i)
    check(state.parameterValues[i] == expected.parameterValues[i], std::string(when) + ": ParameterValues[" + std::to_string(i) + "] is not the conversion of the host values");
}

std::vector<double> renderFaded(pd::PdDsp& dsp, double rate, long samples) {
  std::vector<double> in(static_cast<std::size_t>(samples)), out(static_cast<std::size_t>(samples));
  for (long n = 0; n < samples; ++n) in[static_cast<std::size_t>(n)] = signal(n, rate);
  dsp.startFade();
  dsp.process(in.data(), nullptr, out.data(), static_cast<int>(samples));
  return out;
}

double relativeError(const std::vector<double>& a, const std::vector<double>& b) {
  double d = 0, r = 0;
  for (std::size_t i = 0; i < a.size(); ++i) {
    d += (a[i] - b[i]) * (a[i] - b[i]);
    r += b[i] * b[i];
  }
  return r > 0 ? std::sqrt(d / r) : std::sqrt(d);
}

int reset() {
  const std::vector<double> first = otherValues(false), second = otherValues(true);
  pd::PdDsp dsp(48000, nullptr);
  for (int id = 0; id < pdgen::kParamCount; ++id) dsp.setHostValue(id, first[static_cast<std::size_t>(id)]);
  std::vector<double> in(24000), out(24000);
  for (long n = 0; n < 24000; ++n) in[static_cast<std::size_t>(n)] = signal(n, 48000);
  dsp.process(in.data(), nullptr, out.data(), 24000);  // 0.5 s at the first values

  dsp.reset(48000, second.data());  // the same rate: the host's current values, not the export-time ones, and not the old ones
  checkStateMatches(dsp, 48000, second, "reset at the same rate");
  {
    pd::PdDsp direct(48000, second.data());
    const double error = relativeError(renderFaded(dsp, 48000, 24000), renderFaded(direct, 48000, 24000));
    check(error < 1e-5, "after a same-rate reset the output differs from a directly constructed instance by " + std::to_string(error));
  }

  dsp.reset(44100, first.data());  // another rate
  checkStateMatches(dsp, 44100, first, "reset at another rate");
  {
    pd::PdDsp direct(44100, first.data());
    const double error = relativeError(renderFaded(dsp, 44100, 22050), renderFaded(direct, 44100, 22050));
    check(error < 1e-5, "after a reset to another rate the output differs from a directly constructed instance by " + std::to_string(error));
  }
  std::puts("reset: parameters, ramp targets and output follow the host values after a reset at the same and at another rate");
  return 0;
}

struct Instance {
  explicit Instance(const double* initial, double phase) : dsp(48000, initial), phase(phase) {}
  void block(long b, double* out) {
    if (b % 75 == 0)
      for (int id = 0; id < pdgen::kParamCount; ++id) dsp.setHostValue(id, 0.5 + 0.4 * std::sin(0.01 * b + id + phase));
    double in[64];
    for (int n = 0; n < 64; ++n) in[n] = signal(b * 64 + n, 48000);
    dsp.process(in, nullptr, out, 64);
  }
  pd::PdDsp dsp;
  double phase;
};

constexpr long kBlocks = 375;  // 0.5 s in blocks of 64

std::vector<double> renderSingle(const double* initial, double phase) {
  Instance one(initial, phase);
  std::vector<double> out(static_cast<std::size_t>(kBlocks) * 64);
  for (long b = 0; b < kBlocks; ++b) one.block(b, out.data() + b * 64);
  return out;
}

bool identical(const std::vector<double>& a, const std::vector<double>& b) {
  return a.size() == b.size() && std::memcmp(a.data(), b.data(), a.size() * sizeof(double)) == 0;
}

int instances() {
  const std::vector<double> valuesB = otherValues(false);
  const std::vector<double> refA = renderSingle(nullptr, 0.0), refB = renderSingle(valuesB.data(), 2.0);
  check(!identical(refA, refB), "the two instances' renders do not differ, so the test shows nothing");

  Instance a(nullptr, 0.0), b(valuesB.data(), 2.0);
  std::vector<double> outA(refA.size()), outB(refB.size());
  for (long k = 0; k < kBlocks; ++k) {
    a.block(k, outA.data() + k * 64);
    b.block(k, outB.data() + k * 64);
  }
  check(identical(outA, refA), "instance A, interleaved with B, differs from its own single-instance render");
  check(identical(outB, refB), "instance B, interleaved with A, differs from its own single-instance render");
  const auto counted = a.dsp.debugState().writes;

  std::vector<double> threadA(refA.size()), threadB(refB.size());
  {
    Instance ta(nullptr, 0.0), tb(valuesB.data(), 2.0);
    std::thread x([&] { for (long k = 0; k < kBlocks; ++k) ta.block(k, threadA.data() + k * 64); });
    std::thread y([&] { for (long k = 0; k < kBlocks; ++k) tb.block(k, threadB.data() + k * 64); });
    x.join();
    y.join();
  }
  check(identical(threadA, refA), "instance A, on its own thread, differs from its own single-instance render");
  check(identical(threadB, refB), "instance B, on its own thread, differs from its own single-instance render");

  std::printf("instances: interleaved and threaded renders are bit-identical to the single-instance renders\n");
  std::printf("writes reduction=%ld parameters=%ld scratch=%ld history=%ld oversampler=%ld jacobian=%ld\n", counted.reduction,
              counted.parameters, counted.scratch, counted.history, counted.oversampler, counted.jacobian);
  return 0;
}

int asan() {
  pd::PdDsp dsp(48000, nullptr);
  std::vector<double> in(24000), out(24000);
  for (long n = 0; n < 24000; ++n) in[static_cast<std::size_t>(n)] = signal(n, 48000);
  dsp.process(in.data(), nullptr, out.data(), 24000);

  dsp.reset(44100, nullptr);
  dsp.startFade();
  dsp.process(in.data(), nullptr, out.data(), 4410);
  for (int n = 0; n < 4410; ++n) check(std::isfinite(out[static_cast<std::size_t>(n)]), "non-finite output at 44.1 kHz after a reset");

  dsp.reset(48000, nullptr);
  const std::vector<double> faded = renderFaded(dsp, 48000, 24000);
  pd::PdDsp plain(48000, nullptr);
  std::vector<double> raw(24000);
  plain.process(in.data(), nullptr, raw.data(), 24000);
  const long total = static_cast<long>(std::nearbyint(0.2 * 48000));
  check(faded[0] == 0.0, "the fade does not start from silence");
  for (long n = 0; n < 24000; ++n) {
    const double gain = n < total ? static_cast<double>(n) / static_cast<double>(total) : 1.0;
    check(std::isfinite(faded[static_cast<std::size_t>(n)]), "non-finite output at 48 kHz after a reset");
    check(std::fabs(faded[static_cast<std::size_t>(n)] - raw[static_cast<std::size_t>(n)] * gain) < 1e-9, "the fade-in is not linear at sample " + std::to_string(n));
  }
  std::puts("asan: reset at 44.1 then 48 kHz, finite output, linear 200 ms fade-in");
  return 0;
}

// S-ADVERSARIAL: a host (or a saved state) can hand the plug-in NaN, infinite or enormous parameter values, and blocks of any
// size. Neither may reach the engine as a non-finite control (a recovery per block, silence for ever), or index a switch table
// out of range (pd_plugin_dsp.hpp clamp01 and position).
int hostile() {
  const double bad[] = {std::nan(""), std::numeric_limits<double>::infinity(), -std::numeric_limits<double>::infinity(), 1e308, -1e308, 2.0, -1.0};
  const int sizes[] = {1, 2, 7, 63, 64, 65, 255, 256, 257, 1000, 4097};
  for (int id = 0; id < pdgen::kParamCount; ++id) {
    for (const double v : bad) {
      // The reference gets the value the plug-in must end up with: NaN is ignored, anything else is clamped to 0..1.
      const bool ignored = std::isnan(v);
      const double expected = v < 0 ? 0.0 : (v > 1 ? 1.0 : v);
      pd::PdDsp dsp(48000, nullptr), reference(48000, nullptr);
      std::vector<double> in(8192), out(8192), refOut(8192);
      long n = 0;
      auto run = [&](int count) {
        for (int i = 0; i < count; ++i, ++n) in[static_cast<std::size_t>(i)] = signal(n, 48000);
        dsp.process(in.data(), nullptr, out.data(), count);
        reference.process(in.data(), nullptr, refOut.data(), count);
        for (int i = 0; i < count; ++i) {
          const std::size_t k = static_cast<std::size_t>(i);
          check(std::isfinite(out[k]), "non-finite output after host value " + std::to_string(v) + " for parameter " + std::to_string(id));
          check(out[k] == refOut[k], "host value " + std::to_string(v) + " for parameter " + std::to_string(id) + " does not give the sound of " + (ignored ? "no change" : std::to_string(expected)));
        }
      };
      for (int size : sizes) run(size);
      dsp.setHostValue(id, v);
      if (!ignored) reference.setHostValue(id, expected);
      for (int size : sizes) run(size);
      check(dsp.recoveries() == 0, "host value " + std::to_string(v) + " for parameter " + std::to_string(id) + " made the engine recover " + std::to_string(dsp.recoveries()) + " time(s)");
      for (int i = 0; i < 20; ++i) run(4096);
    }
  }
  // Automation: every parameter moved at every block, for blocks of each size, including the sizes either side of the engine's chunk.
  for (int id = 0; id < pdgen::kParamCount; ++id) {
    for (int size : sizes) {
      pd::PdDsp dsp(48000, nullptr);
      std::vector<double> in(static_cast<std::size_t>(size)), out(static_cast<std::size_t>(size));
      long n = 0;
      for (int block = 0; block < 300; ++block) {
        dsp.setHostValue(id, (block % 11) / 10.0);
        for (int i = 0; i < size; ++i, ++n) in[static_cast<std::size_t>(i)] = signal(n, 48000);
        dsp.process(in.data(), nullptr, out.data(), size);
        for (int i = 0; i < size; ++i)
          check(std::isfinite(out[static_cast<std::size_t>(i)]), "non-finite output while parameter " + std::to_string(id) + " is automated at block size " + std::to_string(size));
      }
      check(dsp.recoveries() == 0, "automating parameter " + std::to_string(id) + " at block size " + std::to_string(size) + " made the engine recover");
    }
  }
  // The same values at construction and at a reset.
  std::vector<double> values(static_cast<std::size_t>(pdgen::kParamCount > 0 ? pdgen::kParamCount : 1), std::nan(""));
  pd::PdDsp built(48000, values.data());
  built.reset(44100, values.data());
  std::vector<double> in(512, 0.1), out(512);
  built.process(in.data(), nullptr, out.data(), 512);
  for (double y : out) check(std::isfinite(y), "non-finite output after a reset with NaN host values");
  check(built.recoveries() == 0, "a reset with NaN host values made the engine recover");
  std::puts("hostile: NaN, infinite and huge host values and odd block sizes give the sound of the clamped value, finite, with no recovery");
  return 0;
}
#endif

}  // namespace

int main(int argc, char** argv) {
#ifdef PD_TESTING
  const std::string mode = argc > 1 ? argv[1] : "";
  if (mode == "sp3t") return sp3t();
  if (mode == "threads") return threads();
  if (mode == "reset") return reset();
  if (mode == "instances") return instances();
  if (mode == "asan") return asan();
  if (mode == "hostile") return hostile();
  std::fprintf(stderr, "usage: pd_dsp_tests sp3t|threads|reset|instances|asan|hostile\n");
  return 2;
#else
  (void)argc;
  (void)argv;
  std::fprintf(stderr, "build with -DPD_TESTING\n");
  return 2;
#endif
}
