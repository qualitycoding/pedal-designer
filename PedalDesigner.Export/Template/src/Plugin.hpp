#pragma once

#include <atomic>

#include "IPlug_include_in_plug_hdr.h"

#include "Engine.hpp"
#include "pd_plugin_dsp.hpp"

// One parameter per pot or switch, in the order "pd controls" lists them, with IDs 0 to n-1 (D-004). The host's 0 to 1 value
// is the pot's wiper position, and a switch's position index divided by its last index.
constexpr int kNumParams = 0;
constexpr int kNumPresets = 1;

static_assert(kNumParams == pdgen::kParamCount, "the plug-in and its engine disagree about the number of parameters");

using namespace iplug;
using namespace igraphics;

enum EControlTags
{
  kCtrlTagUnsupported = 0,
};

class PdTemplate final : public Plugin
{
public:
  PdTemplate(const InstanceInfo& info);

#if IPLUG_DSP
  void ProcessBlock(sample** inputs, sample** outputs, int nFrames) override;
  void OnReset() override;
  void OnRestoreState() override;
#endif
#if IPLUG_EDITOR
  void OnIdle() override;
#endif

private:
  // Everything the audio thread touches is allocated here, at construction (D-003: no allocation, no lock in the callback).
  pd::PdDsp mDsp;
  double mHostValues[kNumParams + 1] = {};
  std::atomic<bool> mFadeRequested{false};
  std::atomic<bool> mUnsupported{false};
  std::atomic<double> mRate{48000.0};
  bool mShownUnsupported = false;
};
