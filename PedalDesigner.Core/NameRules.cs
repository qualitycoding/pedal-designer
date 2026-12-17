using System.Text.RegularExpressions;

namespace PedalDesigner.Core;

/// <summary>The name rule of plan/DECISIONS.md D-008, shared by block names and export names: a letter, then up to 47
/// letters, digits, spaces, underscores or hyphens, and not a Windows reserved device name in any letter case.</summary>
public static class NameRules
{
    private static readonly Regex Pattern = new(@"^[A-Za-z][A-Za-z0-9 _-]{0,47}\z", RegexOptions.CultureInvariant);

    private static readonly HashSet<string> Reserved = new(StringComparer.OrdinalIgnoreCase)
    {
        "CON", "PRN", "AUX", "NUL",
        "COM1", "COM2", "COM3", "COM4", "COM5", "COM6", "COM7", "COM8", "COM9",
        "LPT1", "LPT2", "LPT3", "LPT4", "LPT5", "LPT6", "LPT7", "LPT8", "LPT9",
    };

    /// <summary>Refuses (as an <see cref="InputException"/>) a name that breaks the rule. <paramref name="what"/> says
    /// what the name is for, as in "Block name".</summary>
    public static void Check(string? name, string what)
    {
        if (name == null || !Pattern.IsMatch(name))
            throw new InputException($"{what} '{name}' is not allowed: use a letter, then up to 47 letters, digits, spaces, '_' or '-'.");
        // Windows ignores trailing spaces and dots, and an extension, when it looks for a device name.
        string stem = name.TrimEnd(' ', '.');
        int dot = stem.IndexOf('.');
        if (dot >= 0)
            stem = stem.Substring(0, dot);
        if (Reserved.Contains(stem.TrimEnd(' ')))
            throw new InputException($"{what} '{name}' is a reserved device name on Windows. Choose another.");
    }
}
