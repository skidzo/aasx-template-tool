namespace AasxTemplateTool.Core;

public enum ToolCommand { Validate, Assess, ExportAdoc, Diff, ReleaseCheck }

public sealed record CliInvocation(
    ToolCommand Command,
    IReadOnlyList<string> Inputs,
    string? ProfilePath,
    string? ReportPath,
    bool Overwrite,
    bool Verbose);

public static class CommandLine
{
    private static readonly IReadOnlyDictionary<string, ToolCommand> Commands = new Dictionary<string, ToolCommand>(StringComparer.Ordinal)
    {
        ["validate"] = ToolCommand.Validate,
        ["assess"] = ToolCommand.Assess,
        ["export-adoc"] = ToolCommand.ExportAdoc,
        ["diff"] = ToolCommand.Diff,
        ["release-check"] = ToolCommand.ReleaseCheck
    };

    public static bool TryParse(IReadOnlyList<string> args, out CliInvocation? invocation, out string? error)
    {
        invocation = null; error = null;
        if (args.Count == 0 || !Commands.TryGetValue(args[0], out var command)) { error = "Expected one of: validate, assess, export-adoc, diff, release-check."; return false; }
        var inputs = new List<string>(); string? profile = null; string? report = null; var overwrite = false; var verbose = false;
        for (var index = 1; index < args.Count; index++)
        {
            var argument = args[index];
            if (argument is "--overwrite") { overwrite = true; continue; }
            if (argument is "--verbose" or "-v") { verbose = true; continue; }
            if (argument is "--profile" or "--report")
            {
                if (++index >= args.Count) { error = $"{argument} requires a local path."; return false; }
                if (argument == "--profile") profile = args[index]; else report = args[index];
                continue;
            }
            if (argument.StartsWith("-", StringComparison.Ordinal)) { error = $"Unknown option: {argument}"; return false; }
            inputs.Add(argument);
        }
        var expectedInputs = command == ToolCommand.Diff ? 2 : 1;
        if (inputs.Count != expectedInputs) { error = $"{args[0]} requires exactly {expectedInputs} local input path(s)."; return false; }
        invocation = new CliInvocation(command, inputs, profile, report, overwrite, verbose); return true;
    }
}
