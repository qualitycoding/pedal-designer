using System.Numerics;
using System.Security.Cryptography;
using System.Text;

namespace PedalDesigner.Export;

/// <summary>One parameter of the exported plug-in: a pot or a switch (plan/DECISIONS.md D-004, Interfaces).</summary>
public sealed record ExportParameter(int Id, string Name, string Kind, double Default, int Steps);

/// <summary>The plug-in's identity (D-008): a hash of its name and its ordered parameter layout, and the four-character code
/// taken from it, so that a re-export that changes the controls is a different plug-in.</summary>
public static class PluginIdentity
{
    private const string Alphabet = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz";

    public static string PluginId(string name, IReadOnlyList<ExportParameter> parameters)
    {
        var text = new StringBuilder(name).Append('\n');
        foreach (ExportParameter p in parameters)
            text.Append(p.Name).Append('\t').Append(p.Kind).Append('\t').Append(p.Steps.ToString(System.Globalization.CultureInfo.InvariantCulture)).Append('\n');
        return Convert.ToHexString(SHA256.HashData(Encoding.UTF8.GetBytes(text.ToString()))).ToLowerInvariant();
    }

    /// <summary>The first four characters of the base-62 form of the hash read as an integer, most significant digit first.</summary>
    public static string FourCharacterCode(string pluginId)
    {
        BigInteger n = BigInteger.Parse("0" + pluginId, System.Globalization.NumberStyles.HexNumber, System.Globalization.CultureInfo.InvariantCulture);
        var digits = new StringBuilder();
        while (n > 0)
        {
            n = BigInteger.DivRem(n, 62, out BigInteger remainder);
            digits.Insert(0, Alphabet[(int)remainder]);
        }
        string code = digits.ToString();
        return code.Length >= 4 ? code.Substring(0, 4) : code.PadRight(4, '0');
    }

    /// <summary>The name iPlug2 shows for a parameter: at most 31 bytes (its buffer is 32, D-004). A longer name becomes its
    /// first 28 bytes, '~' and two base-62 characters of the hash of the name; the manifest keeps the full name.</summary>
    public static string DisplayName(string name)
    {
        if (Encoding.UTF8.GetByteCount(name) <= 31)
            return name;
        string hash = Convert.ToHexString(SHA256.HashData(Encoding.UTF8.GetBytes(name)));
        BigInteger n = BigInteger.Parse("0" + hash, System.Globalization.NumberStyles.HexNumber, System.Globalization.CultureInfo.InvariantCulture);
        string two = string.Concat(Alphabet[(int)(n % 62)], Alphabet[(int)((n / 62) % 62)]);
        return name.Substring(0, 28) + "~" + two;
    }
}
