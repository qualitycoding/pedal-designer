using SpiceForge;

namespace PedalDesigner.Core;

public sealed record PotInfo(string Name, double Position, string Sweep);

public sealed record SwitchInfo(string Name, int Positions, int Position);

public sealed record ControlList(IReadOnlyList<PotInfo> Pots, IReadOnlyList<SwitchInfo> Switches);

/// <summary>The pots and switches of a schematic, named as SchematicProcessor names them (plan/DECISIONS.md D-006).</summary>
public static class Controls
{
    public static ControlList List(string schematicPath)
    {
        SchematicGuard.CheckFile(schematicPath);
        SchematicProcessor processor;
        try
        {
            processor = new SchematicProcessor(schematicPath, 48000, new SchematicProcessorOptions { Channels = 1, DynamicControls = true });
        }
        catch (ArgumentException ex)
        {
            throw new InputException(ex.Message, ex);
        }
        return new ControlList(
            processor.Pots.Select(p => new PotInfo(p.Name, p.DefaultPosition, p.Taper.ToString())).ToList(),
            processor.Switches.Select(s => new SwitchInfo(s.Name, s.Positions, s.DefaultPosition)).ToList());
    }
}
