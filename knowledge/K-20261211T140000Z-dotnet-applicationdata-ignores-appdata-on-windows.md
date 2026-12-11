---
id: K-20261211T140000Z-dotnet-applicationdata-ignores-appdata-on-windows
statement: "On Windows, .NET's Environment.GetFolderPath(SpecialFolder.ApplicationData) uses SHGetKnownFolderPath and ignores the APPDATA environment variable; on Unix it reads XDG_CONFIG_HOME, then $HOME/.config."
status: current
supersedes: []
tags: [subject:dotnet-runtime, tech:dotnet, phase:verification]
applies_to_version: "dotnet/runtime a15914d"
source: { url: "https://github.com/dotnet/runtime/blob/a15914d/src/libraries/System.Private.CoreLib/src/System/Environment.Windows.cs", doi: "", title: "Environment.Windows.cs", locator: "lines 602-624, 775; Unix: Environment.GetFolderPathCore.Unix.cs 155-157", accessed: "2026-12-11", tier: 1 }
confidence: corroborated
derived_from: [P4-01]
discovered_by: planner
run: gen-20261210T175941Z-pedal-designer
recorded_at: 2026-12-11T14:00:00Z
---
Recorded from assumption audit pass 4 (research/audit/pass-4.md P4-01); the auditor read the cited runtime source.
