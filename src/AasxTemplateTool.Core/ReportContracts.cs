using System.Collections.ObjectModel;
using System.Text.Json.Serialization;

namespace AasxTemplateTool.Core;

public enum FindingSeverity
{
    Info,
    Warning,
    Error
}

public sealed record CanonicalLocation(
    string PackagePath,
    string? AasId = null,
    string? SubmodelId = null,
    string? ElementPath = null,
    string? ConceptDescriptionId = null);

public sealed record InputProvenance(string Path, string Sha256);

public sealed record ProfileProvenance(string Identifier, string Version, string Sha256);

public sealed record CompatibilityProvenance(
    string Identifier,
    string UpstreamUrl,
    string Revision,
    string Licence,
    string? CorpusVersion = null);

public sealed record ToolProvenance(string Name, string Version, string Runtime, string OperatingSystem);

public sealed record Finding(
    string Code,
    FindingSeverity Severity,
    string Message,
    CanonicalLocation Location,
    [property: JsonIgnore] IReadOnlyDictionary<string, string>? Evidence = null,
    string? Remediation = null)
{
    [JsonPropertyName("evidence")]
    public IReadOnlyDictionary<string, string> EvidenceForReport { get; } =
        new ReadOnlyDictionary<string, string>(new SortedDictionary<string, string>(
            (Evidence ?? new Dictionary<string, string>()).ToDictionary(pair => pair.Key, pair => pair.Value), StringComparer.Ordinal));
}

public sealed record ReportSummary(int InfoCount, int WarningCount, int ErrorCount)
{
    public static ReportSummary FromFindings(IEnumerable<Finding> findings)
    {
        var all = findings.ToArray();
        return new ReportSummary(
            all.Count(finding => finding.Severity == FindingSeverity.Info),
            all.Count(finding => finding.Severity == FindingSeverity.Warning),
            all.Count(finding => finding.Severity == FindingSeverity.Error));
    }
}

public sealed record ToolReport(
    string SchemaVersion,
    string Command,
    DateTimeOffset GeneratedAtUtc,
    ToolProvenance Tool,
    InputProvenance? Input,
    ProfileProvenance? Profile,
    CompatibilityProvenance? Compatibility,
    IReadOnlyList<Finding> Findings,
    PackageInventory? Inventory = null)
{
    public ReportSummary Summary => ReportSummary.FromFindings(Findings);

    public static ToolReport Create(
        string command,
        DateTimeOffset generatedAtUtc,
        IEnumerable<Finding>? findings = null,
        InputProvenance? input = null,
        ProfileProvenance? profile = null,
        CompatibilityProvenance? compatibility = null,
        PackageInventory? inventory = null)
    {
        return new ToolReport(
            "1.0",
            command,
            generatedAtUtc.ToUniversalTime(),
            new ToolProvenance(ToolMetadata.Name, ToolMetadata.Version, Environment.Version.ToString(), Environment.OSVersion.ToString()),
            input,
            profile,
            compatibility,
            (findings ?? Array.Empty<Finding>()).OrderBy(finding => finding.Code, StringComparer.Ordinal).ThenBy(finding => finding.Location.PackagePath, StringComparer.Ordinal).ToArray(),
            inventory);
    }
}
