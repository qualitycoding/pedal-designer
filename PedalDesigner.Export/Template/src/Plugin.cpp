#include "Plugin.hpp"
#include "IPlug_include_in_plug_src.h"
#include "IControls.h"

PdTemplate::PdTemplate(const InstanceInfo& info)
: iplug::Plugin(info, MakeConfig(kNumParams, kNumPresets))
{
  // The host's 0 to 1 value is the pot's wiper position (D-004).
  GetParam(0)->InitDouble("Level", 0.5, 0.0, 1.0, 0.001);

#if IPLUG_EDITOR
  mMakeGraphicsFunc = [&]() {
    return MakeGraphics(*this, PLUG_WIDTH, PLUG_HEIGHT, PLUG_FPS, GetScaleForScreen(PLUG_WIDTH, PLUG_HEIGHT));
  };

  mLayoutFunc = [&](IGraphics* pGraphics) {
    pGraphics->AttachPanelBackground(COLOR_GRAY);
    pGraphics->LoadFont("Roboto-Regular", ROBOTO_FN);
    const IRECT bounds = pGraphics->GetBounds().GetPadded(-20.f);
    pGraphics->AttachControl(new IVKnobControl(bounds.GetCentredInside(120.f), 0, "Level"));
  };
#endif
}

#if IPLUG_DSP
void PdTemplate::ProcessBlock(sample** inputs, sample** outputs, int nFrames)
{
  const double gain = GetParam(0)->Value();
  const int nChans = NOutChansConnected();
  for (int s = 0; s < nFrames; s++)
    for (int c = 0; c < nChans; c++)
      outputs[c][s] = inputs[c][s] * gain;
}
#endif
