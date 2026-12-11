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
