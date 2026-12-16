# Engine inventory: what the generated step reads, and what writes it

Plan step S-009 action 1 (lesson L-20261210T194600Z-engine-scope-read-from-one-file). The step lambda
(`CompiledCircuit.StepLambda`, translated by `CppEmitter`) and the Jacobian evaluator read arrays that the
C# engine fills outside the lambda. Each is listed with the routine that writes it at run time in SpiceForge at
73b0f3f and the routine in `PedalDesigner.Export/Template/src/pd_runtime.hpp` that takes its place. The generated
`State` (one per engine instance, in `Engine.cpp`) holds every array as a member, so two engines share nothing.

| Array read by the step | Written at run time by (C#) | Port (C++) |
| --- | --- | --- |
| `Zr`, `Qzr`, `CPr`, `Czr`, `Gain`, `Source`, `TermGain`, `FreeGain`, `ConstraintGain`, `ConstraintSource`, `Constant`, `ConstraintConstant` (the reduction's live arrays) | `LinearPortReduction.Update` (through `Through`, `Fold`, `Keep`), called by `CompiledCircuit.RunSteps` once per call through `plan.UpdateReduction()` | `pd::Reduction::update`, called by `pd::Engine::runSteps` once per block; the mask arrays (`Used`, `Varies`, `First`) are emitted from `LinearPortReduction.Snapshot()` |
| `ParameterValues` (the runtime parameters: pot wipers, switch resistances) | `PotControl.Apply` and `SwitchControl.Apply` in `SchematicProcessor`, every 32 samples while a control moves and at the start of each block | `pd::PotControl::apply`, `pd::SwitchControl::apply` (with `latch`, `advance`, `jumpTo`), called by `pd::Engine::runChunk` |
| `augmented`, `stepSolution`, `groupRows` (Newton scratch) | the step itself, and `CircuitInterpreter.SolveLinearStep` | scratch members of `State`, zeroed by `resetScratch`; `pd::GroupSolver::solve` replaces `SolveLinearStep` |
| history rows (`p_history`), `y`, `time`, `inputPrevious` | `CompiledCircuit.RunSteps` (row rotation, copy of `y`, `time += substep`) | `pd::Engine::runSteps` |
| oversampler input and the speaker sum | `LinearOversampler`, `SchematicProcessor.Process` | `pd::Engine::runChunk` |
| Jacobian symbols and results | `LinearPortReduction.Update` (evaluates `nonlinearEvaluator`) | the emitted `evaluateJacobian`, called by `pd::Reduction::update` |

Arrays the step tree names as constants but nothing writes (zero at construction) are emitted as zero-initialised
scratch members; an array that is nonzero and not listed above is refused by the emitter (exit 4), so a new array in a
later SpiceForge revision cannot be exported silently with stale data.
