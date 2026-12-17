using System.Text;
using PedalDesigner.Core;

namespace PedalDesigner.Export;

/// <summary>
/// The one writer through which schematic-derived text reaches generated C++ (plan/DECISIONS.md D-004): printable ASCII is
/// kept, <c>"</c>, <c>\</c> and <c>?</c> are escaped (the last so that no trigraph can form), and anything else, a control
/// character or a character outside ASCII, is refused as an <see cref="InputException"/>. For a name without <c>?</c> the
/// literal equals Python's <c>json.dumps</c> of the name, which T-028 checks.
/// </summary>
public static class LiteralWriter
{
    public static string Quote(string text, string what)
    {
        var literal = new StringBuilder("\"");
        foreach (char c in text)
        {
            if (c == '"' || c == '\\' || c == '?')
                literal.Append('\\').Append(c);
            else if (c >= 0x20 && c <= 0x7E)
                literal.Append(c);
            else
                throw new InputException($"{what} '{text}' holds a character that the generated source cannot carry (only printable ASCII is allowed).");
        }
        return literal.Append('"').ToString();
    }
}
