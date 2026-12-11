namespace PedalDesigner.Core;

/// <summary>
/// The input was wrong, not the program: a malformed or hostile schematic, an unknown control name, a bad value. The
/// command line reports it as exit code 4 (plan/DECISIONS.md, Interfaces).
/// </summary>
public sealed class InputException : Exception
{
    public InputException(string message) : base(message) { }

    public InputException(string message, Exception inner) : base(message, inner) { }
}

/// <summary>The simulation produced a non-finite sample (AA-32). The command line reports it as exit code 6.</summary>
public sealed class NonFiniteOutputException : Exception
{
    public NonFiniteOutputException(string message) : base(message) { }
}
