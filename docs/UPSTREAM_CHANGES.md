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
