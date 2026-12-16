#include "Plugin.hpp"
#include "IPlug_include_in_plug_src.h"
#include "IControls.h"

#include <cstdio>

PdTemplate::PdTemplate(const InstanceInfo& info)
: iplug::Plugin(info, MakeConfig(kNumParams, kNumPresets))
, mDsp(48000.0, pdgen::kParamDefault)
{
  // @PARAMETERS@

#if IPLUG_EDITOR
  mMakeGraphicsFunc = [&]() {
    return MakeGraphics(*this, PLUG_WIDTH, PLUG_HEIGHT, PLUG_FPS, GetScaleForScreen(PLUG_WIDTH, PLUG_HEIGHT));
  };

  mLayoutFunc = [&](IGraphics* pGraphics) {
    pGraphics->AttachPanelBackground(COLOR_GRAY);
    pGraphics->LoadFont("Roboto-Regular", ROBOTO_FN);
    const IRECT bounds = pGraphics->GetBounds().GetPadded(-10.f);
    // @CONTROLS@
    pGraphics->AttachControl(new ITextControl(bounds.GetFromBottom(20.f), "", IText(14.f, COLOR_RED)), kCtrlTagUnsupported);
  };
#endif
}

#if IPLUG_DSP
void PdTemplate::OnReset()
{
  for (int i = 0; i < kNumParams; i++)
    mHostValues[i] = GetParam(i)->GetNormalized();
  mDsp.reset(GetSampleRate(), mHostValues);
  mDsp.startFade();
  mRate.store(GetSampleRate());
  mUnsupported.store(!mDsp.supported());
}

void PdTemplate::OnRestoreState()
{
  // A restored state only sets parameter values; the audio thread starts the fade-in at its next block (D-003, PM5-10).
  mFadeRequested.store(true);
}

void PdTemplate::ProcessBlock(sample** inputs, sample** outputs, int nFrames)
{
  static_assert(sizeof(sample) == sizeof(double), "pd_plugin_dsp.hpp processes doubles");
  const int nIn = NInChansConnected();
  const int nOut = NOutChansConnected();
  if (nOut == 0)
    return;
  if (nIn == 0)
  {
    for (int c = 0; c < nOut; c++)
      for (int s = 0; s < nFrames; s++)
        outputs[c][s] = 0.0;
    return;
  }
  if (!mDsp.supported())
  {
    // At a rate there is no engine for, the input passes through unchanged (D-003).
    for (int c = 0; c < nOut; c++)
      for (int s = 0; s < nFrames; s++)
        outputs[c][s] = inputs[c < nIn ? c : nIn - 1][s];
    return;
  }
  for (int i = 0; i < kNumParams; i++)
    mDsp.setHostValue(i, GetParam(i)->GetNormalized());
  if (mFadeRequested.exchange(false))
    mDsp.startFade();
  mDsp.process(inputs[0], nIn > 1 ? inputs[1] : nullptr, outputs[0], nFrames);
  for (int c = 1; c < nOut; c++)
    for (int s = 0; s < nFrames; s++)
      outputs[c][s] = outputs[0][s];
}
#endif

#if IPLUG_EDITOR
void PdTemplate::OnIdle()
{
  const bool unsupported = mUnsupported.load();
  if (unsupported == mShownUnsupported || GetUI() == nullptr)
    return;
  mShownUnsupported = unsupported;
  if (IControl* label = GetUI()->GetControlWithTag(kCtrlTagUnsupported))
  {
    char text[160] = "";
    if (unsupported)
      std::snprintf(text, sizeof text, "Unsupported sample rate: %g Hz (supported: 44.1, 48, 88.2, 96 kHz)", mRate.load());
    static_cast<ITextControl*>(label)->SetStr(text);
  }
}
#endif
