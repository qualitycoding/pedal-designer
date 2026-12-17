// The decisions behind Pedal Designer's dialogs (src/pedal.ts), which need no page: what can be captured as a block, which
// names are acceptable, how two sets of engine settings compare and what a failed build says. Run by `npm test`.

import { RequestError } from "../src/client";
import { buildFailure, capturable, comparisonText, exportFolder, nameProblem, portNames, settingsDiffer, type EngineSettings } from "../src/pedal";
import type { SymbolElement } from "../src/protocol";

declare const process: { exit(code: number): never };

let failures = 0;
function check(what: string, ok: boolean, detail = "") {
  if (!ok) {
    failures++;
    console.log(`FAIL ${what} ${detail}`);
  }
}

const symbol = (type: string, name: string): SymbolElement => ({
  id: name || "x",
  kind: "symbol",
  position: [0, 0],
  rotation: 0,
  flip: false,
  component: { type: `${type}, Circuit, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null`, properties: name ? { Name: name } : {} },
});

// Capturable selections (D-006: no Input, Speaker or Port).
check("empty selection", !capturable([]).ok);
const two = capturable([symbol("Circuit.Resistor", "R2"), symbol("Circuit.Capacitor", "C2")]);
check("R2 and C2", two.ok && two.names.join() === "R2,C2");
check("input refused", !capturable([symbol("Circuit.Input", "V1")]).ok);
check("speaker refused", !capturable([symbol("Circuit.Resistor", "R1"), symbol("Circuit.Speaker", "O1")]).ok);
check("port refused", !capturable([symbol("Circuit.Port", "P1")]).ok);
check("unnamed refused", !capturable([symbol("Circuit.Resistor", "")]).ok);
check("a type that merely starts like Port is allowed", capturable([symbol("Circuit.PortableThing", "T1")]).ok);

// Names (D-008).
check("good name", nameProblem("Fuzz Face 2") === null);
for (const bad of ["", "2fuzz", "a/b", "x".repeat(49), " lead", "Bass & Mid"]) check(`bad name ${JSON.stringify(bad)}`, nameProblem(bad) !== null);
check("48 characters", nameProblem("a" + "b".repeat(47)) === null);

// Port names.
check("ports empty", portNames("  ").length === 0);
check("ports split", portNames("In, Out  Gnd").join() === "In,Out,Gnd");

// The engine settings comparison (D-003).
const fixed: EngineSettings = { oversample: 8, iteration_cap: 8, resampling: "linear" };
check("same settings", !settingsDiffer(fixed, { ...fixed }));
check("4x differs", settingsDiffer({ ...fixed, oversample: 4 }, fixed));
check("sinc differs", settingsDiffer({ ...fixed, resampling: "sinc" }, fixed));
check("cap differs", settingsDiffer({ ...fixed, iteration_cap: 32 }, fixed));
check(
  "comparison sentence",
  comparisonText({ preview: { oversample: 4, iteration_cap: 32, resampling: "sinc" }, export: fixed }) === "Preview runs at 4x, sinc, cap 32; the export uses 8x, linear, cap 8.",
);

// Folders.
check("posix folder", exportFolder("/home/a/pedals", "Fuzz") === "/home/a/pedals/Fuzz");
check("windows folder", exportFolder("C:\\Users\\a", "Fuzz") === "C:\\Users\\a\\Fuzz");
check("trailing separator", exportFolder("/x/", "Fuzz") === "/x/Fuzz");

// Failed builds.
const missing = buildFailure(new RequestError("export.build", { code: "unsupported", message: "no cmake", details: { error: "toolchain-missing", missing: ["CMake", "a C++ compiler"] } }));
check("toolchain list", missing.missing.join() === "CMake,a C++ compiler" && missing.text.includes("missing"));
const other = buildFailure(new RequestError("export.build", { code: "bad_request", message: "was not written by export.emit" }));
check("other failure", other.missing.length === 0 && other.text.includes("export.emit"));
check("plain error", buildFailure(new Error("boom")).text === "boom");

console.log(failures === 0 ? "pedal: all checks passed" : `pedal: ${failures} failure(s)`);
process.exit(failures === 0 ? 0 : 1);
