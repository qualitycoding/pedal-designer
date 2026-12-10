# Question tree (R1)

Profile branch: Engineering (`software`). Each leaf names what it informs.

- Q1 Base: which open project to fork?
  - Q1.1 SpiceForge licence, platforms, maturity, live pots and switches (informs D-002, A-003)
  - Q1.2 What SpiceForge lacks against A-008: RKM shorthand, pre-flight checks, block capture, per-design VST3 export (informs D-002, D-005 to D-008)
  - Q1.3 Can the planning sandbox build and run SpiceForge (.NET 10)? (informs D-009, spike placement)
- Q2 Export engine: how does an exported plug-in reproduce the live simulation?
  - Q2.1 How is SpiceForge's step function represented (expression tree, interpreter)? (informs D-003)
  - Q2.2 Does a C++ emitter exist already? (informs D-003)
  - Q2.3 What runtime pieces besides the step does an exported engine need (coefficient update, oversampler, DC start)? (informs D-003, D-004)
  - Q2.4 WDF (chowdsp_wdf, wdf_compiler), Faust and NAM alternatives: needed? (informs D-003 rejected alternatives)
- Q3 Plug-in shell
  - Q3.1 iPlug2 licence and Linux VST3 support at a pinnable commit (informs D-004, A-005)
  - Q3.2 VST3 SDK version and licence (informs D-004)
  - Q3.3 Plug-in validation tool and CLI (pluginval) (informs T-### for VST3 validity)
- Q4 Verification references
  - Q4.1 Can ngspice produce references matching SpiceForge's oversampling semantics? (informs T-### engine accuracy)
  - Q4.2 What tolerance separates a correct engine from a wrong one? (informs frozen thresholds)
  - Q4.3 LiveSPICE device equations versus ngspice models (diode, BJT, thermal voltage) (informs fixtures)
- Q5 Subcircuits and blocks
  - Q5.1 Does LiveSPICE support subcircuits and addressing controls inside them? (informs D-006)
- Q6 Values
  - Q6.1 Does LiveSPICE's value parser accept RKM notation (4k7)? (informs D-005)
- Q7 CI
  - Q7.1 Runner labels and action tags that exist (informs plan/ENVIRONMENT.md)
  - Q7.2 Can this session push workflow files and read CI results? (informs D-009)
- Q8 Licensing of what the fork brings in (ASIO, UILayout, MonoGame) (informs D-010)
