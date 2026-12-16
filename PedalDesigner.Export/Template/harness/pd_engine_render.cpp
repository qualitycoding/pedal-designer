// pd_engine_render - renders a file through the exported engine, headless: the same PdDsp code the plug-in's ProcessBlock
// calls (plan/DECISIONS.md, Interfaces). Usage:
//   pd_engine_render --in <f64le> --out <f64le> [--param id=value]... [--param-at seconds:id=value]... [--ramp-ms ms]
//                    [--rate R] [--report-capped] [--stereo-dup] [--fade]
// Pot values are wiper positions 0..1 and switch values are position indices; they go through the plug-in's own
// host-value conversion. The last line on standard error is one JSON object, {"recoveries": n}, plus "capped_steps" with
// --report-capped. Exit codes: 0, 2 usage, 4 unsupported rate or bad input, 6 internal (a non-finite recovery happened).
#ifdef _MSC_VER
#define _CRT_SECURE_NO_WARNINGS
#endif
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <utility>
#include <vector>

#include "Engine.hpp"
#include "pd_plugin_dsp.hpp"

namespace {

struct Event {
  long sample;
  int id;
  double value;
};

int usage(const char* why) {
  std::fprintf(stderr, "pd_engine_render: %s\n", why);
  std::fprintf(stderr, "usage: pd_engine_render --in <f64le> --out <f64le> [--param id=value]... [--param-at seconds:id=value]... "
                       "[--ramp-ms ms] [--rate R] [--report-capped] [--stereo-dup] [--fade]\n");
  return 2;
}

bool parseId(const std::string& text, int* id, double* value) {
  const std::size_t eq = text.find('=');
  if (eq == std::string::npos || eq == 0) return false;
  char* end = nullptr;
  const long parsed = std::strtol(text.substr(0, eq).c_str(), &end, 10);
  if (*end != '\0' || parsed < 0 || parsed >= pdgen::kParamCount) return false;
  *id = static_cast<int>(parsed);
  const std::string rest = text.substr(eq + 1);
  *value = std::strtod(rest.c_str(), &end);
  return !rest.empty() && *end == '\0';
}

// A plain value (wiper position, or switch position index) as the host's normalised value.
double normalise(int id, double plain) {
  if (id < pdgen::kPotCount) return plain;
  const int positions = pdgen::kParamPositions[id];
  return positions > 1 ? plain / (positions - 1) : 0;
}

}  // namespace

int main(int argc, char** argv) {
  std::string inPath, outPath;
  double rate = 48000, rampMs = 0;
  bool reportCapped = false, stereoDup = false, fade = false;
  std::vector<double> initial(pdgen::kParamDefault, pdgen::kParamDefault + (pdgen::kParamCount > 0 ? pdgen::kParamCount : 1));
  std::vector<std::pair<double, std::pair<int, double>>> timed;
  for (int i = 1; i < argc; ++i) {
    const std::string a = argv[i];
    if (a == "--in" || a == "--out" || a == "--param" || a == "--param-at" || a == "--ramp-ms" || a == "--rate") {
      if (i + 1 >= argc) return usage("missing value");
      const char* v = argv[++i];
      if (a == "--in") inPath = v;
      else if (a == "--out") outPath = v;
      else if (a == "--ramp-ms") rampMs = std::atof(v);
      else if (a == "--rate") rate = std::atof(v);
      else if (a == "--param") {
        int id = 0;
        double value = 0.0;
        if (!parseId(v, &id, &value)) return usage("bad --param");
        initial[static_cast<std::size_t>(id)] = normalise(id, value);
      } else {
        const std::string text = v;
        const std::size_t colon = text.find(':');
        if (colon == std::string::npos) return usage("bad --param-at");
        int id = 0;
        double value = 0.0;
        if (!parseId(text.substr(colon + 1), &id, &value)) return usage("bad --param-at");
        timed.push_back({std::atof(text.substr(0, colon).c_str()), {id, normalise(id, value)}});
      }
    } else if (a == "--report-capped") reportCapped = true;
    else if (a == "--stereo-dup") stereoDup = true;
    else if (a == "--fade") fade = true;
    else return usage(("unknown argument " + a).c_str());
  }
  if (inPath.empty() || outPath.empty()) return usage("--in and --out are required");

  pd::PdDsp dsp(rate, initial.data());
  if (!dsp.supported()) {
    std::fprintf(stderr, "Unsupported sample rate: %g Hz (supported: 44100, 48000, 88200, 96000)\n", rate);
    return 4;
  }
  dsp.setRampsMilliseconds(rampMs, 0);
  if (fade) dsp.startFade();

  std::vector<double> input;
  {
    std::FILE* f = std::fopen(inPath.c_str(), "rb");
    if (f == nullptr) {
      std::fprintf(stderr, "cannot read %s\n", inPath.c_str());
      return 4;
    }
    std::fseek(f, 0, SEEK_END);
    const long bytes = std::ftell(f);
    std::fseek(f, 0, SEEK_SET);
    input.resize(static_cast<std::size_t>(bytes) / sizeof(double));
    const std::size_t got = input.empty() ? 0 : std::fread(input.data(), sizeof(double), input.size(), f);
    std::fclose(f);
    if (got != input.size()) {
      std::fprintf(stderr, "short read of %s\n", inPath.c_str());
      return 4;
    }
  }

  // Events in time order (ties keep their order), each on the sample nearest its time, as pd render places them.
  std::vector<Event> events;
  {
    std::vector<std::pair<double, std::size_t>> order;
    for (std::size_t k = 0; k < timed.size(); ++k) order.push_back({timed[k].first, k});
    std::stable_sort(order.begin(), order.end(), [](const auto& a, const auto& b) { return a.first < b.first; });
    for (const auto& o : order)
      events.push_back({static_cast<long>(std::nearbyint(o.first * rate)), timed[o.second].second.first, timed[o.second].second.second});
  }

  const int blockSize = 4096;
  const long total = static_cast<long>(input.size());
  std::vector<double> output(input.size(), 0.0);
  long frames = 0;
  std::size_t nextEvent = 0;
  while (frames < total) {
    const int count = static_cast<int>(std::min<long>(blockSize, total - frames));
    // Split the block where events fall, so each takes effect on its own sample (Render.cs 105-120).
    std::vector<int> bounds = {0, count};
    for (std::size_t k = nextEvent; k < events.size() && events[k].sample < frames + count; ++k)
      bounds.push_back(static_cast<int>(std::max<long>(0, events[k].sample - frames)));
    std::sort(bounds.begin(), bounds.end());
    bounds.erase(std::unique(bounds.begin(), bounds.end()), bounds.end());
    for (std::size_t part = 0; part + 1 < bounds.size(); ++part) {
      const int start = bounds[part], length = bounds[part + 1] - start;
      for (; nextEvent < events.size() && events[nextEvent].sample <= frames + start; ++nextEvent)
        dsp.setHostValue(events[nextEvent].id, events[nextEvent].value);
      if (length == 0) continue;
      const double* in = input.data() + frames + start;
      dsp.process(in, stereoDup ? in : nullptr, output.data() + frames + start, length);
    }
    frames += count;
  }

  std::FILE* f = std::fopen(outPath.c_str(), "wb");
  if (f == nullptr || (!output.empty() && std::fwrite(output.data(), sizeof(double), output.size(), f) != output.size())) {
    std::fprintf(stderr, "cannot write %s\n", outPath.c_str());
    return 4;
  }
  std::fclose(f);
  if (reportCapped)
    std::fprintf(stderr, "{\"recoveries\": %ld, \"capped_steps\": %ld}\n", dsp.recoveries(), dsp.cappedSteps());
  else
    std::fprintf(stderr, "{\"recoveries\": %ld}\n", dsp.recoveries());
  return dsp.recoveries() > 0 ? 6 : 0;
}
