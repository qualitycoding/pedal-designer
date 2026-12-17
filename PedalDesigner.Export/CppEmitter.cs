using System.Linq.Expressions;
using System.Reflection;
using System.Text;
using PedalDesigner.Core;

namespace PedalDesigner.Export;

/// <summary>
/// Translates a LINQ expression tree built by LiveSPICE's compiler (a step lambda, or the Jacobian evaluator) to C++
/// (plan/DECISIONS.md D-003 item 1). It handles exactly the node types and calls those two trees contain: arithmetic,
/// comparisons, Condition/IfThen, Block with variables, Assign, Label/Goto loops, Convert, array access, constants,
/// <c>Math.Abs/Log/Min</c> and the <c>StandardMath</c> functions. Anything else is refused, naming the node type or method
/// (exit 4), after the whole tree has been looked at, so the message lists everything that is not translated.
/// </summary>
internal sealed class CppEmitter
{
    private readonly Func<object, string?> arrayNames;
    private readonly Func<string, string, int[][], string, string> solveLinearStep;
    private readonly Dictionary<ParameterExpression, string> names = new(ReferenceEqualityComparer.Instance);
    private readonly Dictionary<LabelTarget, string> labels = new(ReferenceEqualityComparer.Instance);
    private readonly HashSet<LabelTarget> gotoTargets = new(ReferenceEqualityComparer.Instance);
    private readonly HashSet<LabelTarget> returnTargets = new(ReferenceEqualityComparer.Instance);
    private readonly List<ParameterExpression> locals = new();
    private readonly SortedSet<string> problems = new(StringComparer.Ordinal);

    /// <param name="arrayNames">The C++ expression for an array constant of the tree (by reference), or null if it has none.</param>
    /// <param name="solveLinearStep">The C++ statement for <c>CircuitInterpreter.SolveLinearStep(augmented, solution, groups,
    /// groupRows, size)</c>, given the augmented and solution expressions, the groups and the size expression.</param>
    public CppEmitter(Func<object, string?> arrayNames, Func<string, string, int[][], string, string> solveLinearStep)
    {
        this.arrayNames = arrayNames;
        this.solveLinearStep = solveLinearStep;
    }

    /// <summary>The body of a C++ function for <paramref name="lambda"/>: its variables declared, then its statements.
    /// <paramref name="parameterNames"/> are the C++ names of the lambda's parameters, in order.</summary>
    public string EmitBody(LambdaExpression lambda, IReadOnlyList<string> parameterNames)
    {
        if (lambda.Parameters.Count != parameterNames.Count)
            throw new InputException($"Internal: the step has {lambda.Parameters.Count} parameters, not {parameterNames.Count}.");
        for (int i = 0; i < parameterNames.Count; i++)
            names[lambda.Parameters[i]] = parameterNames[i];
        new Scan(this).Visit(lambda.Body);

        var statements = new StringBuilder();
        Statement(lambda.Body, 1, statements);
        if (problems.Count > 0)
            throw new InputException("The circuit uses something the C++ export cannot translate: " + string.Join("; ", problems.Take(20))
                + (problems.Count > 20 ? $"; and {problems.Count - 20} more" : "") + ".");

        var text = new StringBuilder();
        for (int i = 0; i < locals.Count; i++)
        {
            ParameterExpression local = locals[i];
            string name = names[local];
            text.Append("  ").Append(CType(local.Type)).Append(' ').Append(name).Append(" = ").Append(Zero(local.Type)).Append("; (void)").Append(name).Append(";\n");
        }
        return text.Append(statements).ToString();
    }

    // Finds the variables of every block, and which labels are jumped to.
    private sealed class Scan : ExpressionVisitor
    {
        private readonly CppEmitter owner;
        public Scan(CppEmitter owner) { this.owner = owner; }

        protected override Expression VisitBlock(BlockExpression node)
        {
            foreach (ParameterExpression variable in node.Variables)
                if (!owner.names.ContainsKey(variable))
                {
                    owner.names[variable] = "v" + owner.locals.Count;
                    owner.locals.Add(variable);
                }
            return base.VisitBlock(node);
        }

        protected override Expression VisitGoto(GotoExpression node)
        {
            if (node.Kind == GotoExpressionKind.Return)
                owner.returnTargets.Add(node.Target);
            else
                owner.gotoTargets.Add(node.Target);
            return base.VisitGoto(node);
        }
    }

    private string Label(LabelTarget target)
    {
        if (!labels.TryGetValue(target, out string? name))
            labels[target] = name = "L" + labels.Count;
        return name;
    }

    private static string Indent(int level) => new(' ', 2 * level);

    private string CType(Type type)
    {
        if (type == typeof(double)) return "double";
        if (type == typeof(int)) return "int";
        if (type == typeof(bool)) return "bool";
        if (type == typeof(void)) return "void";
        if (type == typeof(double[])) return "double*";
        if (type == typeof(double[][])) return "double**";
        problems.Add($"a value of type {type}");
        return "double";
    }

    private static string Zero(Type type) =>
        type == typeof(double) ? "0.0" : type == typeof(int) ? "0" : type == typeof(bool) ? "false" : "nullptr";

    // ---- statements ----

    private void Statement(Expression e, int level, StringBuilder text)
    {
        string pad = Indent(level);
        switch (e.NodeType)
        {
            case ExpressionType.Block:
            {
                // A return label's default value is only reached by falling off the end: after a `return` it is dead code,
                // which MSVC /W4 reports as C4702.
                bool afterReturn = false;
                foreach (Expression child in ((BlockExpression)e).Expressions)
                {
                    if (afterReturn && child is LabelExpression dead && returnTargets.Contains(dead.Target))
                        continue;
                    Statement(child, level, text);
                    afterReturn = child is GotoExpression { Kind: GotoExpressionKind.Return };
                }
                return;
            }
            case ExpressionType.Default:
                return;
            case ExpressionType.Label:
            {
                var label = (LabelExpression)e;
                if (returnTargets.Contains(label.Target))
                {
                    if (label.DefaultValue != null && label.DefaultValue.Type != typeof(void))
                        text.Append(pad).Append("return ").Append(Value(label.DefaultValue)).Append(";\n");
                }
                else if (gotoTargets.Contains(label.Target))
                    text.Append(Indent(level - 1)).Append(Label(label.Target)).Append(":;\n");
                return;
            }
            case ExpressionType.Goto:
            {
                var go = (GotoExpression)e;
                switch (go.Kind)
                {
                    case GotoExpressionKind.Goto:
                        text.Append(pad).Append("goto ").Append(Label(go.Target)).Append(";\n");
                        break;
                    case GotoExpressionKind.Return:
                        text.Append(pad).Append(go.Value == null ? "return;" : "return " + Value(go.Value) + ";").Append('\n');
                        break;
                    default:
                        problems.Add($"a {go.Kind} jump");
                        break;
                }
                return;
            }
            case ExpressionType.Conditional:
            {
                var c = (ConditionalExpression)e;
                if (c.Type != typeof(void))
                    break;   // a value used as a statement: fall through to the expression form
                text.Append(pad).Append("if (").Append(Value(c.Test)).Append(") {\n");
                Statement(c.IfTrue, level + 1, text);
                if (c.IfFalse.NodeType != ExpressionType.Default)
                {
                    text.Append(pad).Append("} else {\n");
                    Statement(c.IfFalse, level + 1, text);
                }
                text.Append(pad).Append("}\n");
                return;
            }
        }
        text.Append(pad).Append(Value(e)).Append(";\n");
    }

    // ---- expressions ----

    private string Value(Expression e)
    {
        switch (e.NodeType)
        {
            case ExpressionType.Constant:
                return Constant((ConstantExpression)e);
            case ExpressionType.Parameter:
                if (names.TryGetValue((ParameterExpression)e, out string? name))
                    return name;
                problems.Add("a variable that is never declared");
                return "0";
            case ExpressionType.Add: return Binary(e, "+");
            case ExpressionType.Subtract: return Binary(e, "-");
            case ExpressionType.Multiply: return Binary(e, "*");
            case ExpressionType.Divide: return Binary(e, "/");
            case ExpressionType.Equal: return Binary(e, "==");
            case ExpressionType.NotEqual: return Binary(e, "!=");
            case ExpressionType.LessThan: return Binary(e, "<");
            case ExpressionType.LessThanOrEqual: return Binary(e, "<=");
            case ExpressionType.GreaterThan: return Binary(e, ">");
            case ExpressionType.GreaterThanOrEqual: return Binary(e, ">=");
            case ExpressionType.AndAlso: return Binary(e, "&&");
            case ExpressionType.OrElse: return Binary(e, "||");
            case ExpressionType.And: return Binary(e, e.Type == typeof(bool) ? "&&" : "&");
            case ExpressionType.Or: return Binary(e, e.Type == typeof(bool) ? "||" : "|");
            case ExpressionType.Negate:
                return "(-(" + Value(((UnaryExpression)e).Operand) + "))";
            case ExpressionType.Not:
                if (e.Type != typeof(bool))
                {
                    problems.Add($"Not of a {e.Type}");
                    return "0";
                }
                return "(!" + Value(((UnaryExpression)e).Operand) + ")";
            case ExpressionType.Convert:
            {
                var u = (UnaryExpression)e;
                if (u.Operand.Type == u.Type)
                    return Value(u.Operand);
                if (u.Type == typeof(double) && (u.Operand.Type == typeof(int) || u.Operand.Type == typeof(bool)))
                    return "static_cast<double>(" + Value(u.Operand) + ")";
                problems.Add($"a conversion from {u.Operand.Type} to {u.Type}");
                return "0";
            }
            case ExpressionType.ArrayIndex:
            {
                var b = (BinaryExpression)e;
                return Value(b.Left) + "[" + Value(b.Right) + "]";
            }
            case ExpressionType.Index:
            {
                var i = (IndexExpression)e;
                if (i.Indexer != null || i.Arguments.Count != 1)
                {
                    problems.Add("an indexer that is not an array element");
                    return "0";
                }
                return Value(i.Object!) + "[" + Value(i.Arguments[0]) + "]";
            }
            case ExpressionType.Conditional:
            {
                var c = (ConditionalExpression)e;
                if (c.Type == typeof(void))
                {
                    problems.Add("a Condition without a value used as a value");
                    return "0";
                }
                return "(" + Value(c.Test) + " ? " + Value(c.IfTrue) + " : " + Value(c.IfFalse) + ")";
            }
            case ExpressionType.Block:
            {
                // A block's value is its last expression's; the others run first, in order (C++'s comma operator).
                IReadOnlyList<Expression> parts = ((BlockExpression)e).Expressions;
                return "(" + string.Join(", ", parts.Select(Value)) + ")";
            }
            case ExpressionType.Assign:
            {
                var b = (BinaryExpression)e;
                return "(" + Value(b.Left) + " = " + Value(b.Right) + ")";
            }
            case ExpressionType.AndAssign:
            {
                var b = (BinaryExpression)e;
                string left = Value(b.Left);
                return b.Type == typeof(bool) ? "(" + left + " = " + left + " && " + Value(b.Right) + ")" : "(" + left + " &= " + Value(b.Right) + ")";
            }
            case ExpressionType.OrAssign:
            {
                var b = (BinaryExpression)e;
                string left = Value(b.Left);
                return b.Type == typeof(bool) ? "(" + left + " = " + left + " || " + Value(b.Right) + ")" : "(" + left + " |= " + Value(b.Right) + ")";
            }
            case ExpressionType.AddAssign: return Compound(e, "+=");
            case ExpressionType.SubtractAssign: return Compound(e, "-=");
            case ExpressionType.MultiplyAssign: return Compound(e, "*=");
            case ExpressionType.DivideAssign: return Compound(e, "/=");
            case ExpressionType.PreIncrementAssign:
                return "(++" + Value(((UnaryExpression)e).Operand) + ")";
            case ExpressionType.PreDecrementAssign:
                return "(--" + Value(((UnaryExpression)e).Operand) + ")";
            case ExpressionType.Call:
                return Call((MethodCallExpression)e);
            default:
                problems.Add($"a {e.NodeType} node");
                return "0";
        }
    }

    private string Binary(Expression e, string op)
    {
        var b = (BinaryExpression)e;
        return "(" + Value(b.Left) + " " + op + " " + Value(b.Right) + ")";
    }

    private string Compound(Expression e, string op)
    {
        var b = (BinaryExpression)e;
        return "(" + Value(b.Left) + " " + op + " " + Value(b.Right) + ")";
    }

    private string Constant(ConstantExpression c)
    {
        switch (c.Value)
        {
            case double d: return CppData.Literal(d);
            case int i: return CppData.Literal(i);
            case bool b: return b ? "true" : "false";
            case double[] or double[][]:
            {
                string? name = arrayNames(c.Value);
                if (name == null)
                    problems.Add($"an array constant of type {c.Type} that the engine does not hold");
                return name ?? "nullptr";
            }
            default:
                problems.Add($"a constant of type {c.Type}");
                return "0";
        }
    }

    private string Call(MethodCallExpression call)
    {
        MethodInfo m = call.Method;
        string declaring = m.DeclaringType?.FullName ?? "";
        string signature = $"{declaring}.{m.Name}({string.Join(", ", m.GetParameters().Select(p => p.ParameterType.Name))})";

        if (m.IsStatic && m.Name == "SolveLinearStep" && m.DeclaringType?.Name == "CircuitInterpreter")
        {
            if (call.Arguments.Count == 5 && call.Arguments[2] is ConstantExpression { Value: int[][] groups })
                return solveLinearStep(Value(call.Arguments[0]), Value(call.Arguments[1]), groups, Value(call.Arguments[4]));
            problems.Add("a SolveLinearStep call with arguments that are not the engine's arrays");
            return "0";
        }
        if (m.Name == "CallSegment")
        {
            problems.Add("CallSegment (black-box segment mode)");
            return "0";
        }
        if (!m.IsStatic)
        {
            problems.Add($"the call {signature}");
            return "0";
        }

        string? function = null;
        Type[] types = m.GetParameters().Select(p => p.ParameterType).ToArray();
        bool allDouble = types.All(t => t == typeof(double));
        if (declaring == "ComputerAlgebra.LinqCompiler.StandardMath")
        {
            bool isIf = m.Name == "If" && types.Length == 3 && (types[0] == typeof(bool) || types[0] == typeof(double)) && types[1] == typeof(double) && types[2] == typeof(double);
            if (allDouble || isIf)
                function = "pd::sm::" + m.Name;
        }
        else if (declaring == "System.Math")
        {
            if (allDouble && types.Length == 1)
                function = m.Name switch
                {
                    "Abs" => "std::fabs", "Log" => "std::log", "Exp" => "std::exp", "Sqrt" => "std::sqrt",
                    "Floor" => "std::floor", "Ceiling" => "std::ceil", "Sin" => "std::sin", "Cos" => "std::cos",
                    "Tan" => "std::tan", "Tanh" => "std::tanh", "Sinh" => "std::sinh", "Cosh" => "std::cosh",
                    "Asin" => "std::asin", "Acos" => "std::acos", "Atan" => "std::atan", _ => null,
                };
            else if (allDouble && types.Length == 2 && m.Name == "Pow")
                function = "std::pow";
            else if (types.Length == 2 && types.All(t => t == typeof(int)) && (m.Name == "Min" || m.Name == "Max"))
                function = m.Name == "Min" ? "(std::min<int>)" : "(std::max<int>)";
        }
        if (function == null)
        {
            problems.Add($"the method {signature}");
            return "0";
        }
        return function + "(" + string.Join(", ", call.Arguments.Select(Value)) + ")";
    }
}
