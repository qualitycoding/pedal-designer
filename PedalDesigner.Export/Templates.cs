using System.Reflection;
using System.Text;

namespace PedalDesigner.Export;

/// <summary>The files of <c>PedalDesigner.Export/Template</c>, embedded in this assembly under the names
/// <c>Template/&lt;path&gt;</c>.</summary>
internal static class Templates
{
    private static readonly Assembly Assembly = typeof(Templates).Assembly;

    /// <summary>Every template file's path relative to the template folder, with '/' separators, in a fixed order.</summary>
    public static IReadOnlyList<string> Paths { get; } = Assembly.GetManifestResourceNames()
        .Select(n => n.Replace('\\', '/'))
        .Where(n => n.StartsWith("Template/", StringComparison.Ordinal))
        .Select(n => n.Substring("Template/".Length))
        .OrderBy(n => n, StringComparer.Ordinal)
        .ToList();

    public static byte[] ReadBytes(string path)
    {
        string name = Assembly.GetManifestResourceNames().First(n => n.Replace('\\', '/') == "Template/" + path);
        using Stream stream = Assembly.GetManifestResourceStream(name)!;
        using var copy = new MemoryStream();
        stream.CopyTo(copy);
        return copy.ToArray();
    }

    /// <summary>A text template, with CR LF read as LF.</summary>
    public static string ReadText(string path) =>
        new UTF8Encoding(false).GetString(ReadBytes(path)).TrimStart('﻿').Replace("\r\n", "\n");
}
