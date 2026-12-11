#pragma once

#include "IPlug_include_in_plug_hdr.h"

// One parameter per pot or switch, in the order "pd controls" lists them, with IDs 0 to n-1 (D-004).
constexpr int kNumParams = 1;
constexpr int kNumPresets = 1;

using namespace iplug;
using namespace igraphics;

class PdTemplate final : public Plugin
{
public:
  PdTemplate(const InstanceInfo& info);

#if IPLUG_DSP
  void ProcessBlock(sample** inputs, sample** outputs, int nFrames) override;
#endif
};
