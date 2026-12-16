using System.Text;
using System.Text.RegularExpressions;

namespace PedalDesigner.Export;

/// <summary>The text of every file of the generated C++ project, by path relative to the output folder (plan/DECISIONS.md
/// D-004, D-008). The files that carry no design-specific text are copied from the template as they are.</summary>
internal static class ProjectFiles
{
    private static readonly string[] Copied =
    {
        "resources/main.rc", "src/pd_runtime.hpp", "src/pd_plugin_dsp.hpp", "harness/pd_engine_render.cpp", "harness/pd_engine_bench.cpp",
    };

    public static Dictionary<string, string> Build(string name, string code, IReadOnlyList<ExportParameter> parameters, string engineHeader, string engineSource)
    {
        string target = name.Replace(' ', '_');
        string project = target + "-" + code;
        var files = new Dictionary<string, string>(StringComparer.Ordinal);
        foreach (string path in Copied)
            files[path] = Templates.ReadText(path);
        files["src/Engine.hpp"] = engineHeader;
        files["src/Engine.cpp"] = engineSource;
        files["CMakeLists.txt"] = Templates.ReadText("CMakeLists.txt").Replace("PdTemplate", project);
        files["config.h"] = Config(Templates.ReadText("config.h"), name, project, code, parameters.Count);
        files["src/Plugin.hpp"] = PluginHeader(Templates.ReadText("src/Plugin.hpp"), parameters.Count);
        files["src/Plugin.cpp"] = PluginSource(Templates.ReadText("src/Plugin.cpp"), parameters, name);
        files["NOTICE.txt"] = Notice();
        return files;
    }

    private static string Config(string template, string name, string project, string code, int count)
    {
        string text = Replace(template, @"#define PLUG_NAME ""PdTemplate""", "#define PLUG_NAME " + LiteralWriter.Quote(name, "Plug-in name"));
        text = Replace(text, "#define PLUG_UNIQUE_ID 'PdTm'", $"#define PLUG_UNIQUE_ID '{code}'");
        text = Replace(text, "#define PLUG_MFR_ID 'PdMf'", "#define PLUG_MFR_ID 'QcPd'");
        text = Replace(text, "#define PLUG_CLASS_NAME PdTemplate", "#define PLUG_CLASS_NAME PdPlugin");
        text = Replace(text, @"#define BUNDLE_NAME ""PdTemplate""", $"#define BUNDLE_NAME \"{project}\"");
        text = Replace(text, @"#define SHARED_RESOURCES_SUBPATH ""PdTemplate""", $"#define SHARED_RESOURCES_SUBPATH \"{project}\"");
        text = Replace(text, @"#define PLUG_CHANNEL_IO ""1-1 2-2""", @"#define PLUG_CHANNEL_IO ""1-1 1-2 2-2""");
        (int width, int height) = EditorSize(count);
        text = Replace(text, "#define PLUG_WIDTH 400", $"#define PLUG_WIDTH {width}");
        text = Replace(text, "#define PLUG_HEIGHT 300", $"#define PLUG_HEIGHT {height}");
        return text;
    }

    private static string PluginHeader(string template, int count)
    {
        string text = Regex.Replace(template, @"constexpr int kNumParams = \d+;", $"constexpr int kNumParams = {count};");
        if (!text.Contains($"kNumParams = {count};", StringComparison.Ordinal))
            throw new InvalidOperationException("The template's Plugin.hpp has no kNumParams line.");
        return text.Replace("PdTemplate", "PdPlugin");
    }

    private const int ColumnsPerRow = 6;
    private const int CellWidth = 100;
    private const int CellHeight = 120;

    /// <summary>The editor's size: at least 300 x 120 (D-008), else one cell per control, at most 6 to a row, and a strip below for the
    /// unsupported-rate message.</summary>
    internal static (int Width, int Height) EditorSize(int count)
    {
        int columns = Math.Min(Math.Max(count, 1), ColumnsPerRow);
        int rows = Math.Max((count + ColumnsPerRow - 1) / ColumnsPerRow, 1);
        return (Math.Max(300, columns * CellWidth + 20), Math.Max(120, rows * CellHeight + 20 + 24));
    }

    private static string PluginSource(string template, IReadOnlyList<ExportParameter> parameters, string name)
    {
        var declarations = new StringBuilder();
        var controls = new StringBuilder();
        int rows = Math.Max((parameters.Count + ColumnsPerRow - 1) / ColumnsPerRow, 1);
        int columns = Math.Min(Math.Max(parameters.Count, 1), ColumnsPerRow);
        var inv = System.Globalization.CultureInfo.InvariantCulture;
        foreach (ExportParameter p in parameters)
        {
            string literal = LiteralWriter.Quote(PluginIdentity.DisplayName(p.Name), "Control name");
            string cell = $"bounds.GetGridCell({p.Id / ColumnsPerRow}, {p.Id % ColumnsPerRow}, {rows}, {columns})";
            if (p.Kind == "pot")
            {
                declarations.Append("  GetParam(").Append(p.Id).Append(")->InitDouble(").Append(literal).Append(", ")
                    .Append(p.Default.ToString("R", inv)).Append(", 0.0, 1.0, 0.001);\n");
                controls.Append("    pGraphics->AttachControl(new IVKnobControl(").Append(cell).Append(".GetCentredInside(90.f), ")
                    .Append(p.Id).Append(", ").Append(literal).Append("));\n");
            }
            else
            {
                int positions = p.Steps + 1;
                int initial = (int)Math.Round(p.Default * p.Steps);
                declarations.Append("  GetParam(").Append(p.Id).Append(")->InitEnum(").Append(literal).Append(", ").Append(initial.ToString(inv))
                    .Append(", ").Append(positions.ToString(inv)).Append(");\n");
                if (positions == 2)
                    controls.Append("    pGraphics->AttachControl(new IVSwitchControl(").Append(cell).Append(".GetCentredInside(90.f, 60.f), ")
                        .Append(p.Id).Append(", ").Append(literal).Append("));\n");
                else
                    controls.Append("    pGraphics->AttachControl(new IVTabSwitchControl(").Append(cell).Append(".GetCentredInside(90.f, 60.f), ")
                        .Append(p.Id).Append(", {").Append(string.Join(", ", Enumerable.Range(1, positions).Select(n => "\"" + n.ToString(inv) + "\"")))
                        .Append("}, ").Append(literal).Append("));\n");
            }
        }
        if (parameters.Count == 0)
            controls.Append("    pGraphics->AttachControl(new ITextControl(bounds.GetCentredInside(280.f, 40.f), ")
                .Append(LiteralWriter.Quote(name, "Plug-in name")).Append(", IText(24.f)));\n");
        string text = Replace(template, "  // @PARAMETERS@\n", declarations.ToString());
        text = Replace(text, "    // @CONTROLS@\n", controls.ToString());
        return text.Replace("PdTemplate", "PdPlugin");
    }

    private static string Notice() =>
        "Notices for this exported plug-in\n" +
        "\n" +
        "The plug-in is generated by Pedal Designer (MIT licence, https://github.com/qualitycoding/pedal-designer). It contains:\n" +
        "\n" +
        "- Code generated from a circuit by pd export emit, and pd_runtime.hpp and pd_plugin_dsp.hpp from this repository (MIT).\n" +
        "- The engine algorithms of SpiceForge (MIT), which build on LiveSPICE (MIT), at commit " + Exporter.SpiceForgeCommit + ".\n" +
        "- iPlug2 (zlib-style licence, https://github.com/iPlug2/iPlug2) at commit " + Exporter.IPlug2Commit + ".\n" +
        "- The VST3 SDK by Steinberg Media Technologies GmbH (MIT licence from version 3.8), tag " + Exporter.Vst3SdkTag + ".\n" +
        "- The Roboto font (Apache-2.0), used for the editor's labels.\n" +
        "\n" +
        "VST is a trademark of Steinberg Media Technologies GmbH.\n";

    private static string Replace(string text, string from, string to)
    {
        if (!text.Contains(from, StringComparison.Ordinal))
            throw new InvalidOperationException($"The template no longer holds '{from.Trim()}'.");
        return text.Replace(from, to, StringComparison.Ordinal);
    }
}
