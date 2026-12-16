// Pedal Designer's additions to the editor (plan/PLAN.md S-012, plan/DECISIONS.md D-003, D-006, D-007, D-008):
//
// - the pre-flight panel: each problem the server finds, with its code and message; clicking one selects the elements
//   at fault;
// - block capture: a dialog for the block's name and its port names, and a "My Blocks" section in the library;
// - the export dialog: a name, an output folder, the comparison of the preview's engine settings with the export's
//   fixed ones (which has to be confirmed when they differ), and a Build button that writes the C++ project and builds
//   the VST3.
//
// The decisions that need no page (which selections can be captured, whether a name is acceptable, how two sets of
// engine settings compare) are plain functions, tested in test/conformance.ts.

import { chooseFile, type Place } from "./fileDialog";
import { RequestError, type ApiClient } from "./client";
import type { SchematicDocument, SymbolElement } from "./protocol";

function h<K extends keyof HTMLElementTagNameMap>(tag: K, props: Partial<HTMLElementTagNameMap[K]> = {}, ...children: (Node | string)[]) {
  const e = document.createElement(tag);
  Object.assign(e, props);
  e.append(...children);
  return e;
}

/** Sets the test id of an element (the page's `data-testid`s are listed in plan/DECISIONS.md, Editor test ids). */
function testId<T extends Element>(element: T, id: string): T {
  element.setAttribute("data-testid", id);
  return element;
}

// ---- Pure decisions ----

/** The component types a block cannot hold (Blocks.cs): the circuit's own input and output, and a block's terminals. */
const NotInABlock = ["Circuit.Input,", "Circuit.Speaker,", "Circuit.Port,"];

/** What a selection means for "Capture block": the names to capture, or why it cannot be. */
export type Capturable = { ok: true; names: string[] } | { ok: false; reason: string };

export function capturable(selected: SymbolElement[]): Capturable {
  if (selected.length === 0) return { ok: false, reason: "Select the components to turn into a block." };
  const names: string[] = [];
  for (const s of selected) {
    const type = s.component.type;
    if (NotInABlock.some((t) => type.startsWith(t))) return { ok: false, reason: "A block cannot hold the Input, the Speaker or a Port." };
    const name = s.component.properties["Name"] ?? "";
    if (name === "") return { ok: false, reason: "Every component in a block needs a name." };
    names.push(name);
  }
  return { ok: true, names };
}

/** D-008's name rule (NameRules.cs): a letter, then letters, digits, spaces, "_" and "-", 48 characters at most. The server
 * also refuses reserved names and is the authority; this only saves a round trip for the common mistakes. */
export function nameProblem(name: string): string | null {
  if (name === "") return "Give it a name.";
  if (!/^[A-Za-z][A-Za-z0-9 _-]{0,47}$/.test(name)) return "Use a letter first, then letters, digits, spaces, _ or -, up to 48 characters in all.";
  return null;
}

/** Port names as typed: separated by commas or spaces; none typed means the server names them P1, P2, ... */
export function portNames(text: string): string[] {
  return text.split(/[\s,]+/).filter((p) => p !== "");
}

export interface EngineSettings {
  oversample: number;
  iteration_cap: number;
  resampling: string;
}

export interface EngineSettingsPair {
  preview: EngineSettings;
  export: EngineSettings;
}

/** "8x, linear, cap 8". */
export function describeSettings(s: EngineSettings): string {
  return `${s.oversample}x, ${s.resampling}, cap ${s.iteration_cap}`;
}

export function settingsDiffer(a: EngineSettings, b: EngineSettings): boolean {
  return a.oversample !== b.oversample || a.iteration_cap !== b.iteration_cap || a.resampling !== b.resampling;
}

/** The sentence the export dialog shows (D-003). */
export function comparisonText(pair: EngineSettingsPair): string {
  return `Preview runs at ${describeSettings(pair.preview)}; the export uses ${describeSettings(pair.export)}.`;
}

/** The folder the export is written to: a folder named for the plug-in, inside the folder that was chosen. */
export function exportFolder(parent: string, name: string): string {
  const separator = parent.includes("\\") ? "\\" : "/";
  return parent.endsWith("\\") || parent.endsWith("/") ? parent + name : `${parent}${separator}${name}`;
}

/** What a failed build tells the person, in plain words: the missing tools if it names them, else the server's message. */
export function buildFailure(error: unknown): { text: string; missing: string[] } {
  if (error instanceof RequestError) {
    const details = error.error.details as { error?: string; missing?: unknown } | undefined;
    if (details?.error === "toolchain-missing" && Array.isArray(details.missing)) {
      const missing = details.missing.map(String);
      return { text: "This computer is missing tools that the build needs:", missing };
    }
    return { text: error.error.message, missing: [] };
  }
  return { text: (error as Error).message, missing: [] };
}

// ---- Pre-flight ----

export interface Problem {
  code: string;
  message: string;
  /** Element ids in the document. */
  elements: string[];
}

export interface PreflightResult {
  errors: Problem[];
  warnings: Problem[];
}

/** The pre-flight panel under the workspace. */
export class PreflightPanel {
  constructor(
    private readonly root: HTMLElement,
    private readonly selectElements: (ids: string[]) => void,
  ) {}

  /** Shown while the checks run (the cost check takes a couple of seconds). */
  running() {
    this.root.hidden = false;
    this.root.replaceChildren(this.title("Pre-flight"), h("div", { className: "muted", textContent: "Checking…" }));
  }

  failed(message: string) {
    this.root.hidden = false;
    this.root.replaceChildren(this.title("Pre-flight"), h("div", { className: "error", textContent: `The checks could not run: ${message}` }));
  }

  show(result: PreflightResult) {
    this.root.hidden = false;
    const count = (n: number, what: string) => `${n} ${what}${n === 1 ? "" : "s"}`;
    const summary = `${count(result.errors.length, "error")}, ${count(result.warnings.length, "warning")}`;
    const list = h("ul", { className: "problems" });
    for (const [level, problems] of [["error", result.errors], ["warning", result.warnings]] as const)
      for (const p of problems) list.append(this.problem(level, p));
    this.root.replaceChildren(
      this.title(`Pre-flight: ${summary}`),
      result.errors.length + result.warnings.length === 0 ? h("div", { className: "muted", textContent: "No problems found." }) : list,
    );
  }

  hide() {
    this.root.hidden = true;
  }

  private title(text: string): HTMLElement {
    const close = h("button", { textContent: "×", title: "Close the pre-flight panel" });
    close.addEventListener("click", () => this.hide());
    return h("div", { className: "panel-title preflight-title" }, h("span", { textContent: text }), close);
  }

  private problem(level: "error" | "warning", p: Problem): HTMLElement {
    const button = h("button", { className: `problem ${level}`, title: p.elements.length ? "Select the components involved" : "" });
    button.append(h("code", { textContent: p.code }), h("span", { textContent: ` ${p.message}` }));
    testId(button, `problem-${p.code}`);
    button.addEventListener("click", () => p.elements.length && this.selectElements(p.elements));
    return h("li", {}, button);
  }
}

// ---- Blocks ----

export interface BlockEntry {
  name: string;
  path: string;
  ports: number;
}

/** The "My Blocks" section of the library: the blocks in the block library folder; clicking one opens it in a tab. */
export class BlocksSection {
  private readonly list = h("div", { className: "blocks" });

  constructor(
    root: HTMLElement,
    private readonly client: ApiClient,
    private readonly open: (path: string) => void,
  ) {
    const details = h("details", { className: "category my-blocks", open: true }, h("summary", { textContent: "My Blocks" }), this.list);
    testId(details, "my-blocks");
    root.append(details);
  }

  async refresh() {
    try {
      const reply = await this.client.request<{ library: string; blocks: BlockEntry[] }>("blocks.list");
      if (reply.blocks.length === 0) {
        this.list.replaceChildren(h("div", { className: "muted", textContent: "None yet: select components and press Capture block." }));
        return;
      }
      this.list.replaceChildren(
        ...reply.blocks.map((b) => {
          const button = h("button", { className: "entry block", title: `${b.path}\nClick to open the block in a tab.` });
          button.append(h("span", { className: "name", textContent: b.name }), h("span", { className: "muted", textContent: ` ${b.ports} port${b.ports === 1 ? "" : "s"}` }));
          testId(button, `block-${b.name}`);
          button.addEventListener("click", () => this.open(b.path));
          return button;
        }),
      );
    } catch (e) {
      this.list.replaceChildren(h("div", { className: "error", textContent: (e as Error).message }));
    }
  }
}

/** The capture dialog. Resolves with the captured block's name, or null if it was cancelled. */
export function captureBlockDialog(client: ApiClient, document_: SchematicDocument, names: string[]): Promise<{ name: string; path: string; ports: number } | null> {
  return new Promise((resolve) => {
    const name = testId(h("input", { type: "text", spellcheck: false, placeholder: "Tone Stack" }), "block-name");
    const ports = testId(h("input", { type: "text", spellcheck: false, placeholder: "In, Out, Gnd (optional)" }), "block-ports");
    const overwrite = testId(h("input", { type: "checkbox" }), "block-overwrite");
    const overwriteRow = h("label", { className: "check", hidden: true }, overwrite, " Replace the block of that name that is already there");
    const error = h("div", { className: "error", role: "alert" });
    const capture = testId(h("button", { textContent: "Capture", className: "primary" }), "block-capture-go");
    const cancel = h("button", { textContent: "Cancel" });
    const dialog = h(
      "dialog",
      { className: "file-dialog choice-dialog" },
      h("h2", { textContent: "Capture a block" }),
      h("p", { textContent: `The ${names.length} selected component${names.length === 1 ? "" : "s"} (${names.join(", ")}) become a block in My Blocks. Every connection to the rest of the circuit becomes a port.` }),
      h("label", { className: "field" }, "Block name", name),
      h("label", { className: "field" }, "Port names", ports),
      h("div", { className: "muted", textContent: "Ports are named in the order of the connections, top to bottom, left to right. Leave this empty for P1, P2 and so on." }),
      overwriteRow,
      error,
      h("div", { className: "buttons" }, capture, cancel),
    );
    const finish = (value: { name: string; path: string; ports: number } | null) => {
      dialog.close();
      dialog.remove();
      resolve(value);
    };
    const go = async () => {
      const problem = nameProblem(name.value);
      if (problem) {
        error.textContent = problem;
        return;
      }
      error.textContent = "";
      capture.disabled = true;
      try {
        const reply = await client.request<{ name: string; path: string; ports: { name: string }[] }>("blocks.capture", {
          document: document_,
          select: names,
          name: name.value,
          ...(portNames(ports.value).length ? { ports: portNames(ports.value) } : {}),
          overwrite: overwrite.checked,
        });
        finish({ name: reply.name, path: reply.path, ports: reply.ports.length });
      } catch (e) {
        const text = e instanceof RequestError ? e.error.message : (e as Error).message;
        error.textContent = text;
        if (/already exists/i.test(text)) overwriteRow.hidden = false;
        capture.disabled = false;
      }
    };
    capture.addEventListener("click", () => void go());
    for (const field of [name, ports]) field.addEventListener("keydown", (e) => e.key === "Enter" && (e.preventDefault(), void go()));
    cancel.addEventListener("click", () => finish(null));
    dialog.addEventListener("cancel", (e) => {
      e.preventDefault();
      finish(null);
    });
    document.body.append(dialog);
    dialog.showModal();
    name.focus();
  });
}

// ---- Export ----

/** What the export dialog needs from the page. */
export interface ExportHost {
  client: ApiClient;
  document(): SchematicDocument | null;
  /** A name to start with. */
  suggestedName(): string;
  /** The folder the folder chooser starts in. */
  startFolder(): string;
  places(): Place[];
  /** The id of the simulation of the schematic shown, when there is one. */
  simulation(): string | null;
  status(text: string, kind?: "info" | "error"): void;
}

export async function exportDialog(host: ExportHost): Promise<void> {
  const document_ = host.document();
  if (!document_) return;
  const sim = host.simulation();

  const name = testId(h("input", { type: "text", spellcheck: false, value: host.suggestedName() }), "export-name");
  const parent = testId(h("input", { type: "text", spellcheck: false, value: host.startFolder() }), "export-out");
  const choose = h("button", { textContent: "Choose…", title: "Choose the folder" });
  const where = h("div", { className: "muted" });
  const nameError = h("div", { className: "error", role: "alert" });
  const settings = testId(h("p", { className: "settings", textContent: "Comparing the engine settings…" }), "export-settings");
  const confirm = testId(h("input", { type: "checkbox" }), "export-confirm");
  const confirmRow = h("label", { className: "check", hidden: true }, confirm, " I understand that the plug-in will sound as the export's engine does, not as the preview");
  const progress = testId(h("pre", { className: "progress", hidden: true }), "export-progress");
  const result = testId(h("div", { className: "result", role: "status" }), "export-result");
  const build = testId(h("button", { textContent: "Build", className: "primary", disabled: true }), "export-build");
  const close = h("button", { textContent: "Close" });

  const dialog = h(
    "dialog",
    { className: "file-dialog export-dialog" },
    h("h2", { textContent: "Export a VST3 plug-in" }),
    h("p", { className: "muted", textContent: "Writes the circuit as a C++ project and builds a VST3 from it. The pre-flight checks run first." }),
    h("label", { className: "field" }, "Plug-in name", name),
    nameError,
    h("label", { className: "field" }, "Output folder", h("span", { className: "path-row" }, parent, choose)),
    where,
    settings,
    confirmRow,
    progress,
    result,
    h("div", { className: "buttons" }, build, close),
  );

  let pair: EngineSettingsPair | null = null;
  let busy = false;
  /** The folder export.emit wrote, once it has: a build that fails for lack of tools is tried again without writing again. */
  let emitted: string | null = null;

  const refresh = () => {
    const problem = nameProblem(name.value);
    nameError.textContent = name.value === "" ? "" : (problem ?? "");
    where.textContent = problem === null && parent.value !== "" ? `Written to ${exportFolder(parent.value, name.value)}` : "";
    const differs = pair !== null && settingsDiffer(pair.preview, pair.export);
    confirmRow.hidden = !differs;
    build.disabled = busy || problem !== null || parent.value === "" || pair === null || (differs && !confirm.checked);
  };
  for (const field of [name, parent]) field.addEventListener("input", () => {
    emitted = null;
    refresh();
  });
  confirm.addEventListener("change", refresh);
  choose.addEventListener("click", () => {
    void chooseFile(host.client, parent.value, { mode: "folder", places: host.places() }).then((path) => {
      if (path) {
        parent.value = path;
        emitted = null;
        refresh();
      }
    });
  });

  const show = (text: string, missing: string[] = [], failed = false) => {
    result.className = failed ? "result error" : "result";
    result.replaceChildren(h("div", { textContent: text }));
    if (missing.length) result.append(h("ul", {}, ...missing.map((m) => h("li", { textContent: m }))));
  };

  build.addEventListener("click", async () => {
    busy = true;
    refresh();
    show("");
    progress.hidden = false;
    progress.textContent = "";
    const out = exportFolder(parent.value, name.value);
    const stop = host.client.on("export.progress", (data) => {
      const message = (data as { message?: string }).message;
      if (message) progress.textContent += `${message}\n`;
    });
    try {
      if (emitted !== out) {
        progress.textContent += "Writing the C++ project…\n";
        await host.client.request("export.emit", { document: document_, name: name.value, out, ...(sim ? { sim } : {}) });
        emitted = out;
      }
      const built = await host.client.request<{ vst3: string }>("export.build", { dir: out });
      show(`Built ${built.vst3}`);
      host.status(`Built ${built.vst3}`);
    } catch (e) {
      const failure = buildFailure(e);
      show(failure.text, failure.missing, true);
      if (failure.missing.length) result.append(h("div", { className: "muted", textContent: `Install them, then press Build again: the C++ project is already written to ${out}.` }));
    } finally {
      stop();
      busy = false;
      refresh();
    }
  });

  close.addEventListener("click", () => dialog.close());
  dialog.addEventListener("cancel", (e) => {
    if (busy) e.preventDefault();
  });
  dialog.addEventListener("close", () => dialog.remove());
  window.document.body.append(dialog);
  dialog.showModal();
  name.select();
  refresh();

  try {
    pair = await host.client.request<EngineSettingsPair>("export.engineSettings", sim ? { sim } : {});
    settings.textContent = comparisonText(pair) + (settingsDiffer(pair.preview, pair.export) ? " They differ, so the plug-in will not sound exactly as the preview does." : "");
    settings.classList.toggle("differs", settingsDiffer(pair.preview, pair.export));
  } catch (e) {
    settings.textContent = `The engine settings could not be read: ${(e as Error).message}`;
    settings.classList.add("differs");
  }
  refresh();
}
