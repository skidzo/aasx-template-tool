using AasxTemplateTool.Core;

if (args.Length == 1 && args[0] == "--version")
{
    Console.WriteLine($"{ToolMetadata.Name} {ToolMetadata.Version}");
    return (int)ExitCode.Success;
}

if (!CommandLine.TryParse(args, out var invocation, out var parseError))
{
    Console.Error.WriteLine($"{ToolMetadata.Name}: {parseError}");
    return (int)ExitCode.InvalidInvocation;
}

        if (!ToolCommandSupport.IsImplemented(invocation!.Command))
        {
            Console.Error.WriteLine($"{ToolMetadata.Name}: {invocation.Command.ToString().ToLowerInvariant()} is not implemented yet");
            return (int)ExitCode.InvalidInvocation;
        }

if (invocation!.Inputs.Any(input => !PathPolicy.IsLocalPath(input)) || (invocation.ProfilePath is { } profile && !PathPolicy.IsLocalPath(profile)) || (invocation.ReportPath is { } candidateReport && !PathPolicy.IsLocalPath(candidateReport)))
{
    Console.Error.WriteLine($"{ToolMetadata.Name}: only local file paths are allowed");
    return (int)ExitCode.InvalidInvocation;
}
if (invocation.ReportPath is { } output && !PathPolicy.IsDistinctOutput(output, invocation.Inputs))
{
    Console.Error.WriteLine($"{ToolMetadata.Name}: report path must differ from input paths");
    return (int)ExitCode.OutputCollision;
}

var inventory = AasxInventoryReader.Read(invocation!.Inputs[0]);
var findings = inventory.Findings.ToList();
ProfileProvenance? profileProvenance = null;
if (invocation.ProfilePath is { } profilePath)
{
    var profileResult = TemplatePolicyProfileReader.Read(profilePath);
    findings.AddRange(profileResult.Findings);
    profileProvenance = profileResult.Profile?.Provenance;
    if (profileResult.Profile is not null && inventory.Inventory is not null)
        findings.AddRange(TemplatePolicyProfileReader.ValidateSemanticIds(profileResult.Profile, inventory.Inventory, inventory.Input.Path));
}

var report = ToolReport.Create(
    invocation.Command.ToString().ToLowerInvariant(),
    DateTimeOffset.UtcNow,
    findings,
    inventory.Input,
    profileProvenance,
    inventory: inventory.Inventory);

var json = ReportJson.Serialize(report);
if (invocation.Verbose) Console.Error.WriteLine(ReportSummaryText.Render(report));
if (invocation.ReportPath is { } reportPath)
{
    var fullReportPath = Path.GetFullPath(reportPath);
    if (File.Exists(fullReportPath) && !invocation.Overwrite)
    {
        Console.Error.WriteLine($"{ToolMetadata.Name}: refusing to overwrite {fullReportPath}");
        return (int)ExitCode.OutputCollision;
    }
    File.WriteAllText(fullReportPath, json);
}
else Console.WriteLine(json);

if (profileProvenance is null && invocation.ProfilePath is not null) return (int)ExitCode.ProfileFailure;
if (!inventory.IsReadable) return (int)ExitCode.InputFailure;
return findings.Any(finding => finding.Severity == FindingSeverity.Error) ? (int)ExitCode.PolicyFailure : (int)ExitCode.Success;
