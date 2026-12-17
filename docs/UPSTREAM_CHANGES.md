| File | Change | Reason (D-###) |
|---|---|---|
| .github/workflows/build.yml | removed | D-002: it used `-latest` runner labels; this repository has its own workflow (S-002) |
| .github/workflows/linux-adapters.yml | removed | D-002: same reason |
| .github/workflows/release.yml | removed | D-002: it publishes releases, which this plan does not do (A-018) |
| .gitignore | union with this repository's lines | D-002 |
| .gitattributes | appended LF pins for `*.sh` and `tests/**`, `.f64` binary | D-010 (frozen-test hashes need LF) |
| README.md | new "Pedal Designer" section above the unchanged SpiceForge text | D-002 |
| CREDITS.md | appended "Pedal Designer additions" | D-010 |
| SpiceForgeServer/About.cs | `Name` is "Pedal Designer (based on SpiceForge)" | D-002 (user-visible title) |
| SpiceForgeWebUI/src/main.ts | document title uses the new name | D-002 |
| SpiceForgeWebUI/static/index.html | page title and brand button use the new name | D-002 |
| SpiceForge.slnx | added PedalDesigner.Core and PedalDesigner.Cli | D-002 (S-003) |
| SpiceForgeServer/Protocol/Session.cs | the socket may be null: a detached session, which `pd server-op` uses to call operations without a socket | D-009 (S-003) |
| SpiceForgeServer/ServerOptions.cs | settings folder is `PedalDesigner` (was `SpiceForge`), with a `PD_SETTINGS_DIR` override for tests | D-003, AA-25 (S-003) |
| SpiceForgeServer/SettingsStore.cs | simulation defaults are 8x, iteration cap 8, linear resampling (were 4, 32, sinc) | D-003, PM2-01 (S-003) |
| SpiceForgeServer/Simulating/Simulation.cs | the fallbacks for missing options are 8, 8 and linear (were 4, 32 and sinc) | D-003 (S-003) |
| SpiceForgeWebUI/src/simulation.ts | the fallbacks shown for missing settings are 8, 8 and linear | D-003 (S-003) |
| SpiceForgeServer/SpiceForgeServer.csproj | references PedalDesigner.Core | D-005 (S-005) |
| SpiceForgeServer/Api.cs | `values.check` also takes `{value, unit}` and answers with the number and canonical text (`CheckOneValue`) | D-005, T-050 (S-005) |
| SpiceForgeServer/Documents/ComponentServices.cs | `CheckValue` reads RKM shorthand (4k7, 100n) before its own conversion | D-005 (S-005) |
| SpiceForgeWebUI/src/help.ts | a "Values" section listing the accepted shorthand | S-005 action 3 |
| DesignDocs/UISpec.md | Properties panel: the shorthand that the server accepts | S-005 action 3 |
| (S-006 step 1: every control-name hit of `grep -rn "nameOrGroup\|Matches(\|\.Group\|prefix +" SpiceForge SpiceForgeServer SpiceForgePlugin`, listed before the edits) | SpiceForge/SchematicProcessor.cs:258,266; SpiceForge/CircuitLoader.cs:115,139,145,173,183; SpiceForge/DynamicSwitches.cs:84-98,124,129,149; SpiceForge/DynamicPots.cs:58-84,104,109,124,130,144; SpiceForgeServer/Documents/CircuitChecker.cs:118-136 (top-level components only, so unchanged); SpiceForgePlugin/SpiceForgePlugin/SpiceForgePlugin.cs:249,325,410,435 (names pass through unchanged and reach `CircuitLoader.SetPots`, which reads old bare names) | D-006 (S-006) |
| SpiceForge/DynamicPots.cs | instance prefix separator "." becomes "/"; `PotParameter.Prefix` and `ControlName` (a group is qualified by its instance path, so groups never gang across instances); `Matches` takes the full qualified name or the qualified group only (the bare `Component.Name` match is gone); symbol names keep dots through `SymbolPath` | D-006 (S-006) |
| SpiceForge/DynamicSwitches.cs | same separator; a switch group is qualified by the instance path; symbol names keep dots | D-006 (S-006) |
| SpiceForge/SchematicProcessor.cs | pots are named by `PotParameter.ControlName` | D-006 (S-006) |
| SpiceForge/CircuitLoader.cs | `PotsOf`, `SwitchesOf`, `SetPots`, `SetSwitches`, `PotNames` recurse with an instance path and match qualified names; with `ignoreUnknown` (saved positions) a bare name that ends exactly one qualified control sets it, and one that fits several is skipped and logged as a warning | D-006 (S-006) |
| SpiceForgeServer/Api.cs | new op `preflight.run` (document as `elements` or as `schx` text) | D-007 (S-007) |
| SpiceForgeServer/Documents/PreflightService.cs | new: reads the document, runs `CircuitChecker.Check`, then Core's `Preflight.Run` | D-007 (S-007) |
| SpiceForgeServer/Api.cs | new ops `blocks.capture` and `blocks.list`; the library folder is `blocks` inside the folder of `ServerOptions.SettingsPath` (the `PedalDesigner` folder of the user's application data, or `$PD_SETTINGS_DIR`) unless the call gives `library` | D-006 (S-008) |
| SpiceForgeServer/Documents/BlocksService.cs | new: the two ops, over Core's `Blocks` | D-006 (S-008) |
| SpiceForgeServer/Api.cs | new ops `export.emit` and `export.engineSettings` | D-003, D-008 (S-009) |
| SpiceForgeServer/Documents/ExportService.cs | new: the two ops, over `PedalDesigner.Export`; the preview settings are the persisted `simulationDefaults`, the export's are fixed at 8x, cap 8, linear | D-003 (S-009) |
| SpiceForgeServer/SpiceForgeServer.csproj | reference to `PedalDesigner.Export` | D-008 (S-009) |
| SpiceForge/CompiledCircuit.cs | instance property `StepLambda` (the tree of that instance's step) and `Plan`, both internal; `Emitter.Lambda` keeps the tree | D-003 (S-009) |
| SpiceForge/ExpressionEvaluator.cs | internal `Tree`: the tree that was compiled | D-003 (S-009) |
| SpiceForge/LinearPortReduction.cs | internal `Snapshot()` and the record `ReductionSnapshot`: its constructor data and learned masks | D-003 (S-009) |
| SpiceForge/SchematicProcessor.cs | internal `EngineForExport`, `SpeakerScales`, and `Indices`, `Parameters`, `Contacts` on the controls | D-003 (S-009) |
| SpiceForge/SpiceForge.csproj | `InternalsVisibleTo` `PedalDesigner.Export` | D-003 (S-009) |
| SpiceForgeServer/Protocol/Connection.cs | `PedalDesigner.Core.InputException` is answered as BadRequest, like the server's own input errors | D-008 (S-010) |
| SpiceForgeServer/Documents/SimulationService.cs | property `IsRunning`: whether a simulation is playing, so the pre-flight cost check can skip itself | D-008 (S-010) |
| SpiceForgeServer/Api.cs | new op `export.build`; `preflight.run` takes `bench` and uses `IsRunning` | D-008 (S-010) |
| SpiceForgeServer/Documents/FileService.cs | new `Parse(text, name)`: `Read` from text, with no path and no recent-file entry | D-008, DEV-011 (S-012) |
| SpiceForgeServer/Api.cs | new op `file.parse`; `export.engineSettings` takes `sim` | DEV-011, DEV-012 (S-012) |
| SpiceForgeServer/Simulating/SimulationService.cs | `SettingsOf(id)`: the running simulation's settings | DEV-012 (S-012) |
| SpiceForgeWebUI/src/{main,properties,render,simulation,help}.ts, static/{index.html,style.css}, new src/pedal.ts, test/pedal.ts | test ids; pre-flight panel, block capture, My Blocks, export dialog; open from the browser | S-012 |

