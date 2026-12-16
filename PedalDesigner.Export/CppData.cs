using System.Globalization;
using System.Text;
using PedalDesigner.Core;

namespace PedalDesigner.Export;

/// <summary>Formats numbers and tables as C++ source. Every number goes through <see cref="Literal(double)"/>, so what the
/// compiler reads is exactly what the engine had (lesson L-20261009T120007Z: emitted float literals must be valid and
/// must not be subnormal text).</summary>
internal static class CppData
{
    /// <summary>A C++ expression for <paramref name="value"/>, exact to the bit. Round-trippable decimal text when that
    /// is a valid normal literal; the limits for infinities and NaN; and the bit pattern for a subnormal.</summary>
    public static string Literal(double value)
    {
        if (double.IsNaN(value))
            return "std::numeric_limits<double>::quiet_NaN()";
        if (double.IsPositiveInfinity(value))
            return "std::numeric_limits<double>::infinity()";
        if (double.IsNegativeInfinity(value))
            return "(-std::numeric_limits<double>::infinity())";
        if (value == 0)
            return BitConverter.DoubleToInt64Bits(value) < 0 ? "(-0.0)" : "0.0";
        if (Math.Abs(value) < 2.2250738585072014e-308)
            return $"pd::fromBits(0x{BitConverter.DoubleToUInt64Bits(value):X16}ULL)";
        string text = value.ToString("R", CultureInfo.InvariantCulture);
        if (text.IndexOfAny(new[] { '.', 'E', 'e' }) < 0)
            text += ".0";
        return value < 0 ? "(" + text + ")" : text;
    }

    public static string Literal(int value) => value < 0 ? "(" + value.ToString(CultureInfo.InvariantCulture) + ")" : value.ToString(CultureInfo.InvariantCulture);

    /// <summary>A brace-enclosed list for a table; never empty, since C++ has no zero-length arrays.</summary>
    public static string List<T>(IReadOnlyList<T> values, Func<T, string> format, T padding)
    {
        var sb = new StringBuilder("{");
        int lineStart = 0;
        if (values.Count == 0)
            return "{" + format(padding) + "}";
        for (int i = 0; i < values.Count; i++)
        {
            if (i > 0)
                sb.Append(", ");
            if (sb.Length - lineStart > 110)
            {
                sb.Append('\n').Append("    ");
                lineStart = sb.Length;
            }
            sb.Append(format(values[i]));
        }
        return sb.Append('}').ToString();
    }

    public static string Doubles(IReadOnlyList<double> values) => List(values, Literal, 0.0);
    public static string Ints(IReadOnlyList<int> values) => List(values, Literal, 0);
    public static string Flags(IReadOnlyList<bool> values) => List(values, b => b ? "1" : "0", false);

    /// <summary>A matrix flattened row-major.</summary>
    public static double[] Flatten(double[,] matrix)
    {
        int rows = matrix.GetLength(0), columns = matrix.GetLength(1);
        var flat = new double[rows * columns];
        for (int i = 0; i < rows; i++)
            for (int j = 0; j < columns; j++)
                flat[i * columns + j] = matrix[i, j];
        return flat;
    }

    public static double[] Flatten(double[][] matrix) => matrix.SelectMany(row => row).ToArray();
    public static bool[] Flatten(bool[][] matrix) => matrix.SelectMany(row => row).ToArray();

    /// <summary>A C++ string literal for text the emitter itself wrote (printable ASCII only).</summary>
    public static string Quote(string text) => LiteralWriter.Quote(text, "Text");
}
