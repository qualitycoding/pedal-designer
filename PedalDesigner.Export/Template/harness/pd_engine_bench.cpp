// pd_engine_bench - times the exported engine block by block, through the same PdDsp code the plug-in's ProcessBlock calls
// (plan/DECISIONS.md, Interfaces "bench"). Usage:
//   pd_engine_bench --seconds S [--block 128] [--pot-sweep] [--rate R]
// The input is the fixtures' test signal (82.41 Hz and harmonics 2 to 5) at a 0.5 peak. The first second of blocks is run but
// not measured. With --pot-sweep every pot follows a 0.5 Hz triangle. Prints one JSON object on standard output:
//   {"mean_us_per_sample", "over_half_fraction", "max_block_fraction", "blocks", "warmup_blocks", "recoveries"}
// plus "allocations" (operator new calls after the warm-up) when built with -DPD_BENCH_COUNT_NEW.
// Exit codes: 0, 2 usage, 4 unsupported rate, 6 a non-finite sample or a non-finite recovery (prints {"error":"non-finite"}).
#ifdef _MSC_VER
#define _CRT_SECURE_NO_WARNINGS
#endif
#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <vector>

#ifdef PD_BENCH_COUNT_NEW
#include <atomic>
#include <new>
namespace {
std::atomic<long> gNewCalls{0};
}
void* operator new(std::size_t size) {
  gNewCalls.fetch_add(1, std::memory_order_relaxed);
  if (void* p = std::malloc(size ? size : 1)) return p;
  throw std::bad_alloc();
}
void* operator new[](std::size_t size) { return operator new(size); }
void operator delete(void* p) noexcept { std::free(p); }
void operator delete[](void* p) noexcept { std::free(p); }
void operator delete(void* p, std::size_t) noexcept { std::free(p); }
void operator delete[](void* p, std::size_t) noexcept { std::free(p); }
#endif

#include "Engine.hpp"
#include "pd_plugin_dsp.hpp"

namespace {

int usage(const char* why) {
  std::fprintf(stderr, "pd_engine_bench: %s\n", why);
  std::fprintf(stderr, "usage: pd_engine_bench --seconds S [--block 128] [--pot-sweep] [--rate R]\n");
  return 2;
}

const double kPi = 3.14159265358979323846;

// The test signal of fixtures/make_refs.py: 82.41 Hz and harmonics 2 to 5 with weights 1/k, scaled to a 0.5 peak.
double testSample(double t, double scale) {
  double sum = 0;
  for (int k = 1; k <= 5; ++k) sum += std::sin(2 * kPi * 82.41 * k * t) / k;
  return sum * scale;
}

double triangle(double seconds) {
  const double phase = std::fmod(seconds * 0.5, 1.0);
  return phase < 0.5 ? 2 * phase : 2 * (1 - phase);
}

}  // namespace

int main(int argc, char** argv) {
  double seconds = 0, rate = 48000;
  int block = 128;
  bool potSweep = false;
  for (int i = 1; i < argc; ++i) {
    const std::string a = argv[i];
    if (a == "--pot-sweep") potSweep = true;
    else if (a == "--seconds" || a == "--block" || a == "--rate") {
      if (i + 1 >= argc) return usage("missing value");
      const double v = std::atof(argv[++i]);
      if (a == "--seconds") seconds = v;
      else if (a == "--block") block = static_cast<int>(v);
      else rate = v;
    } else return usage(("unknown argument " + a).c_str());
  }
  if (seconds < 2 || block < 1 || rate <= 0) return usage("--seconds must be at least 2, --block and --rate positive");

  std::vector<double> initial(pdgen::kParamDefault, pdgen::kParamDefault + (pdgen::kParamCount > 0 ? pdgen::kParamCount : 1));
  pd::PdDsp dsp(rate, initial.data());
  if (!dsp.supported()) {
    std::fprintf(stderr, "Unsupported sample rate: %g Hz (supported: 44100, 48000, 88200, 96000)\n", rate);
    return 4;
  }
  dsp.setRampsMilliseconds(5, 0);

  // The peak of the five-sine sum over two seconds, for the 0.5 scaling.
  double peak = 0;
  for (long n = 0; n < static_cast<long>(2 * rate); ++n) peak = std::fmax(peak, std::fabs(testSample(n / rate, 1.0)));
  const double scale = 0.5 / peak;

  const long totalBlocks = static_cast<long>(seconds * rate) / block;
  const long warmupBlocks = static_cast<long>(rate) / block;
  std::vector<double> in(static_cast<std::size_t>(block)), out(static_cast<std::size_t>(block));
  const double blockDurationUs = 1e6 * block / rate;
  long overHalf = 0;
  double maxFraction = 0, totalUs = 0;
  bool finite = true;
  long sampleIndex = 0;
#ifdef PD_BENCH_COUNT_NEW
  long newAtWarmupEnd = 0;
#endif
  for (long b = 0; b < totalBlocks && finite; ++b) {
#ifdef PD_BENCH_COUNT_NEW
    if (b == warmupBlocks) newAtWarmupEnd = gNewCalls.load();
#endif
    for (int n = 0; n < block; ++n) in[static_cast<std::size_t>(n)] = testSample((sampleIndex + n) / rate, scale);
    if (potSweep)
      for (int id = 0; id < pdgen::kPotCount; ++id) dsp.setHostValue(id, triangle(sampleIndex / rate));
    const auto start = std::chrono::steady_clock::now();
    dsp.process(in.data(), nullptr, out.data(), block);
    const auto stop = std::chrono::steady_clock::now();
    sampleIndex += block;
    for (int n = 0; n < block; ++n)
      if (!std::isfinite(out[static_cast<std::size_t>(n)])) finite = false;
    if (b < warmupBlocks) continue;
    const double us = std::chrono::duration<double, std::micro>(stop - start).count();
    totalUs += us;
    if (us > 0.5 * blockDurationUs) ++overHalf;
    maxFraction = std::fmax(maxFraction, us / blockDurationUs);
  }
  const long measured = totalBlocks - warmupBlocks;
#ifdef PD_BENCH_COUNT_NEW
  {
    // The allocation test (plan/PLAN.md S-010 action 2a, AA-22): after the sweep, a 10 s silence tail with the pots still
    // moving, then a reset at 44.1 kHz and one at 48 kHz, each followed by 16 blocks of the test signal. None may allocate.
    std::fill(in.begin(), in.end(), 0.0);
    const long tail = static_cast<long>(10 * rate) / block;
    for (long b = 0; b < tail; ++b) {
      for (int id = 0; id < pdgen::kPotCount; ++id) dsp.setHostValue(id, triangle(sampleIndex / rate));
      dsp.process(in.data(), nullptr, out.data(), block);
      sampleIndex += block;
    }
    for (const double other : {44100.0, 48000.0}) {
      dsp.reset(other, initial.data());
      dsp.startFade();
      for (long b = 0; b < 16; ++b) {
        for (int n = 0; n < block; ++n) in[static_cast<std::size_t>(n)] = testSample((b * block + n) / other, scale);
        dsp.process(in.data(), nullptr, out.data(), block);
      }
    }
  }
#endif
  if (!finite || dsp.recoveries() > 0) {
    std::puts("{\"error\":\"non-finite\"}");
    return 6;
  }
  std::printf("{\"mean_us_per_sample\": %.6f, \"over_half_fraction\": %.6f, \"max_block_fraction\": %.6f, "
              "\"blocks\": %ld, \"warmup_blocks\": %ld, \"recoveries\": %ld",
              totalUs / (static_cast<double>(measured) * block), static_cast<double>(overHalf) / measured, maxFraction,
              measured, warmupBlocks, dsp.recoveries());
#ifdef PD_BENCH_COUNT_NEW
  std::printf(", \"allocations\": %ld", gNewCalls.load() - newAtWarmupEnd);
#endif
  std::puts("}");
  return 0;
}
