using System.Globalization;
using System.Text.RegularExpressions;
using Circuit;
using ComputerAlgebra;

namespace PedalDesigner.Core;

/// <summary>A value that was entered: the number, and the text a schematic stores for it.</summary>
public sealed record ParsedValue(double Value, string Canonical);

/// <summary>
/// Component values as they are typed on a pedal builder's bench (plan/DECISIONS.md D-005): the RKM forms
/// <c>4k7</c>, <c>2M2</c>, <c>4R7</c>, <c>100n</c>, and the SI forms <c>4.7k</c>, <c>4.7 k&#x2126;</c>, <c>10 &#xB5;F</c>.
/// A value is a finite constant; symbolic text such as <c>foo</c>, which LiveSPICE's own parser accepts, is refused.
/// </summary>
public static class Values
{
    private const string MicroSign = "µ";
    private const string GreekMu = "μ";
    private const string OhmSign = "Ω";
    private const string GreekOmega = "Ω";

    // The letter of an RKM value is its decimal point and its multiplier at once.
    private static readonly Dictionary<char, double> Multipliers = new()
    {
        ['p'] = 1e-12, ['n'] = 1e-9, ['u'] = 1e-6, ['µ'] = 1e-6, ['μ'] = 1e-6, ['m'] = 1e-3,
        ['R'] = 1, ['r'] = 1, ['k'] = 1e3, ['K'] = 1e3, ['M'] = 1e6, ['G'] = 1e9,
    };

    private static readonly Dictionary<char, double> SiPrefixes = new()
    {
        ['p'] = 1e-12, ['n'] = 1e-9, ['u'] = 1e-6, ['µ'] = 1e-6, ['μ'] = 1e-6, ['m'] = 1e-3,
        ['k'] = 1e3, ['M'] = 1e6, ['G'] = 1e9,
    };

    private static readonly Regex RkmWithPoint = new(@"^([0-9]*)([pnuµμmRrkKMG])([0-9]+)$", RegexOptions.CultureInvariant);
    private static readonly Regex RkmWithoutPoint = new(@"^([0-9]+)([pnuµμmRrkKMG])$", RegexOptions.CultureInvariant);
    private static readonly Regex Si = new(
        @"^([+-]?)([0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE]([+-]?[0-9]+))?\s*([pnuµμmkMG])?\s*(.*)$",
        RegexOptions.CultureInvariant);

    /// <summary>The unit that <c>pd value parse --unit</c> names: ohm (or the omega), F, H, V or A.</summary>
    public static Units UnitFromName(string name)
    {
        switch (name)
        {
            case "ohm": case "Ohm": case "OHM": case OhmSign: case GreekOmega: return Units.Ohm;
            case "F": return Units.F;
            case "H": return Units.H;
            case "V": return Units.V;
            case "A": return Units.A;
            default: throw new ArgumentException($"'{name}' is not a unit that values use: ohm, F, H, V or A.");
        }
    }

    /// <summary>Parses <paramref name="text"/> as a value in <paramref name="expected"/> units, or throws <see cref="InputException"/>.</summary>
    public static ParsedValue Parse(string text, Units expected)
    {
        if (!IsSupported(expected))
            throw new InputException("Values are entered for resistance, capacitance, inductance, voltage and current only.");
        string trimmed = (text ?? "").Trim();
        if (trimmed.Length == 0)
            throw new InputException("There's no value to read: the text is empty.");
        if (!trimmed.Any(char.IsAsciiDigit))
            throw new InputException($"'{trimmed}' has no digit, so it isn't a value.");

        if (TryParseRkm(trimmed, expected, out ParsedValue? rkm))
            return rkm!;
        if (LooksLikeRkmResistor(trimmed, expected))
            throw new InputException($"'{trimmed}' uses R as its decimal point, which only a resistance can: write the capacitance or inductance with its prefix, such as 4n7.");

        double value = ParseSi(trimmed, expected);
        return Finish(value, expected, trimmed);
    }

    /// <summary>
    /// Parses only the RKM forms (<c>4k7</c>, <c>100n</c>, <c>R47</c>). Returns false for text that isn't one, for the
    /// caller to try something else; a result is always a finite value that suits the units.
    /// </summary>
    public static bool TryParseRkm(string text, Units expected, out ParsedValue? result)
    {
        result = null;
        if (!IsSupported(expected))
            return false;
        string core = StripUnit((text ?? "").Trim(), expected);
        Match m = RkmWithPoint.Match(core);
        if (!m.Success)
            m = RkmWithoutPoint.Match(core);
        if (!m.Success)
            return false;
        char letter = m.Groups[2].Value[0];
        if ((letter == 'R' || letter == 'r') && expected != Units.Ohm)
            return false;
        string whole = m.Groups[1].Value;
        string fraction = m.Groups.Count > 3 ? m.Groups[3].Value : "";
        string number = (whole.Length == 0 ? "0" : whole) + (fraction.Length == 0 ? "" : "." + fraction);
        if (!double.TryParse(number, NumberStyles.AllowDecimalPoint, CultureInfo.InvariantCulture, out double digits))
            return false;
        double value = digits * Multipliers[letter];
        if (Underflowed(number, value))
            throw new InputException($"'{text!.Trim()}' is too small to be a value: it would round to zero.");
        result = Finish(value, expected, text!.Trim());
        return true;
    }

    private static bool LooksLikeRkmResistor(string text, Units expected)
    {
        if (expected == Units.Ohm)
            return false;
        string core = StripUnit(text, expected);
        Match m = RkmWithPoint.Match(core);
        if (!m.Success)
            m = RkmWithoutPoint.Match(core);
        return m.Success && (m.Groups[2].Value == "R" || m.Groups[2].Value == "r");
    }

    private static double ParseSi(string text, Units expected)
    {
        Match m = Si.Match(text);
        if (!m.Success)
            throw new InputException($"'{text}' isn't a value: write a number with an optional prefix and unit, such as 4.7k or 10 {MicroSign}F.");
        string tail = m.Groups[5].Value.Trim();
        if (tail.Length > 0 && !IsUnitSuffix(tail, expected))
            throw new InputException($"'{text}' isn't a value in {UnitName(expected)}: the part '{tail}' isn't {UnitName(expected)}.");
        string number = m.Groups[2].Value + (m.Groups[3].Success ? "E" + m.Groups[3].Value : "");
        if (!double.TryParse(number, NumberStyles.Float, CultureInfo.InvariantCulture, out double digits))
            throw new InputException($"'{text}' isn't a number.");
        double value = digits;
        if (m.Groups[4].Success)
            value *= SiPrefixes[m.Groups[4].Value[0]];
        if (Underflowed(number, value))
            throw new InputException($"'{text}' is too small to be a value: it would round to zero.");
        return m.Groups[1].Value == "-" ? -value : value;
    }

    /// <summary>True when the digits of a number hold a non-zero digit but the value came out as zero (1e-400, or a fraction
    /// with hundreds of leading zeros): a typed value must not turn into an open or short circuit unseen.</summary>
    private static bool Underflowed(string number, double value)
    {
        if (value != 0)
            return false;
        int e = number.IndexOfAny(new[] { 'E', 'e' });
        string mantissa = e >= 0 ? number[..e] : number;
        return mantissa.Any(c => c >= '1' && c <= '9');
    }

    private static ParsedValue Finish(double value, Units expected, string text)
    {
        if (!double.IsFinite(value))
            throw new InputException($"'{text}' is not a finite number.");
        if (value < 0 && (expected == Units.Ohm || expected == Units.F || expected == Units.H))
            throw new InputException($"'{text}' is negative, and a {UnitName(expected)} value can't be.");
        // Twelve significant digits keep a typed value whole through the text; the prefix division adds noise beyond them.
        string canonical = Quantity.ToString(Constant.New(value), expected, "G12", CultureInfo.InvariantCulture);
        return new ParsedValue(value, canonical);
    }

    private static string StripUnit(string text, Units expected)
    {
        if (expected == Units.Ohm)
        {
            foreach (string suffix in new[] { "ohms", "ohm", OhmSign, GreekOmega })
                if (text.EndsWith(suffix, StringComparison.OrdinalIgnoreCase))
                    return text[..^suffix.Length].TrimEnd();
            return text;
        }
        string letter = SuffixOf(expected);
        return text.EndsWith(letter, StringComparison.Ordinal) ? text[..^letter.Length].TrimEnd() : text;
    }

    private static bool IsUnitSuffix(string tail, Units expected)
    {
        if (expected == Units.Ohm)
            return tail.Equals("ohm", StringComparison.OrdinalIgnoreCase) || tail.Equals("ohms", StringComparison.OrdinalIgnoreCase)
                || tail == OhmSign || tail == GreekOmega;
        return tail == SuffixOf(expected);
    }

    private static bool IsSupported(Units u) => u == Units.Ohm || u == Units.F || u == Units.H || u == Units.V || u == Units.A;

    private static string SuffixOf(Units u) => u == Units.F ? "F" : u == Units.H ? "H" : u == Units.V ? "V" : "A";

    private static string UnitName(Units u) =>
        u == Units.Ohm ? "ohms" : u == Units.F ? "farads" : u == Units.H ? "henries" : u == Units.V ? "volts" : "amperes";
}
