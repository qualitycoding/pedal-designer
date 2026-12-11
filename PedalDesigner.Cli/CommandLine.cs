using System.Globalization;

namespace PedalDesigner.Cli;

/// <summary>
/// One command's arguments: positional values, options that take a value (which may be repeated) and flags. The
/// command says which options exist; anything else starting with "--" is a usage error.
/// </summary>
internal sealed class CommandLine
{
    private readonly Dictionary<string, List<string>> values = new(StringComparer.Ordinal);
    private readonly HashSet<string> flags = new(StringComparer.Ordinal);

    public List<string> Positional { get; } = new();

    public CommandLine(string[] args, IEnumerable<string> valued, IEnumerable<string>? flagNames = null)
    {
        var valuedSet = new HashSet<string>(valued, StringComparer.Ordinal);
        var flagSet = new HashSet<string>(flagNames ?? Array.Empty<string>(), StringComparer.Ordinal);
        for (int i = 0; i < args.Length; i++)
        {
            string a = args[i];
            if (a.StartsWith("--", StringComparison.Ordinal) && a.Length > 2)
            {
                if (valuedSet.Contains(a))
                {
                    if (i + 1 >= args.Length)
                        throw new UsageException($"{a} needs a value.");
                    if (!values.TryGetValue(a, out var list))
                        values[a] = list = new List<string>();
                    list.Add(args[++i]);
                }
                else if (flagSet.Contains(a))
                    flags.Add(a);
                else
                    throw new UsageException($"Unknown option '{a}'.");
            }
            else
                Positional.Add(a);
        }
    }

    public bool Flag(string name) => flags.Contains(name);

    public string? Value(string name) => values.TryGetValue(name, out var list) ? list[^1] : null;

    public IReadOnlyList<string> All(string name) => values.TryGetValue(name, out var list) ? list : Array.Empty<string>();

    public string Required(string name) => Value(name) ?? throw new UsageException($"{name} is required.");

    public int Int(string name, int fallback)
    {
        string? text = Value(name);
        if (text == null)
            return fallback;
        return int.TryParse(text, NumberStyles.Integer, CultureInfo.InvariantCulture, out int v)
            ? v : throw new UsageException($"{name} expects a whole number, not '{text}'.");
    }

    public double Double(string name, double fallback)
    {
        string? text = Value(name);
        if (text == null)
            return fallback;
        return double.TryParse(text, NumberStyles.Float, CultureInfo.InvariantCulture, out double v) && double.IsFinite(v)
            ? v : throw new UsageException($"{name} expects a number, not '{text}'.");
    }

    public void ExpectPositional(int count, string usage)
    {
        if (Positional.Count != count)
            throw new UsageException($"Usage: {usage}");
    }
}
