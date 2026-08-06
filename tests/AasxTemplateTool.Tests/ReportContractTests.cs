using System.Text.Json;
using AasxTemplateTool.Core;

namespace AasxTemplateTool.Tests;

public sealed class ReportContractTests
{
    [Fact]
    public void Report_serializes_the_versioned_envelope_with_stable_finding_order()
    {
        var report = ToolReport.Create(
            "validate",
            new DateTimeOffset(2026, 8, 6, 10, 0, 0, TimeSpan.Zero),
            new[]
            {
                new Finding("Z-LAST", FindingSeverity.Warning, "Later", new CanonicalLocation("example.aasx")),
                new Finding("A-FIRST", FindingSeverity.Error, "First", new CanonicalLocation("example.aasx", "aas-1", "submodel-1", "element-1")),
            },
            new InputProvenance("example.aasx", "0123456789abcdef"),
            new ProfileProvenance("idta-02033", "1.0", "abcdef0123456789"));

        using var json = JsonDocument.Parse(ReportJson.Serialize(report));
        var root = json.RootElement;

        Assert.Equal("1.0", root.GetProperty("schemaVersion").GetString());
        Assert.Equal("validate", root.GetProperty("command").GetString());
        Assert.Equal("2026-08-06T10:00:00+00:00", root.GetProperty("generatedAtUtc").GetString());
        Assert.Equal("A-FIRST", root.GetProperty("findings")[0].GetProperty("code").GetString());
        Assert.Equal(1, root.GetProperty("summary").GetProperty("warningCount").GetInt32());
        Assert.Equal(1, root.GetProperty("summary").GetProperty("errorCount").GetInt32());
    }

    [Fact]
    public void Terminal_summary_is_derived_from_report_counts()
    {
        var report = ToolReport.Create("validate", DateTimeOffset.UtcNow, new[]
        {
            new Finding("W", FindingSeverity.Warning, "warning", new CanonicalLocation("x")),
            new Finding("E", FindingSeverity.Error, "error", new CanonicalLocation("x"))
        });
        Assert.Equal("validate: info=0, warning=1, error=1", ReportSummaryText.Render(report));
    }

    [Fact]
    public void Schema_declares_every_required_envelope_field()
    {
        var repositoryRoot = FindRepositoryRoot();
        using var schema = JsonDocument.Parse(File.ReadAllText(Path.Combine(repositoryRoot, "schemas", "report-envelope-1.0.schema.json")));
        var required = schema.RootElement.GetProperty("required").EnumerateArray().Select(value => value.GetString()).ToArray();

        Assert.Equal(new[] { "schemaVersion", "command", "generatedAtUtc", "tool", "findings", "summary" }, required);
    }

    [Fact]
    public void Exit_codes_are_stable_and_documented()
    {
        Assert.Equal(0, (int)ExitCode.Success);
        Assert.Equal(10, (int)ExitCode.PolicyFailure);
        Assert.Equal(20, (int)ExitCode.InvalidInvocation);
        Assert.Equal(21, (int)ExitCode.InputFailure);
        Assert.Equal(22, (int)ExitCode.ProfileFailure);
        Assert.Equal(23, (int)ExitCode.OutputCollision);
        Assert.Equal(24, (int)ExitCode.CompatibilityDivergence);
        Assert.Equal(70, (int)ExitCode.InternalFailure);
    }

    private static string FindRepositoryRoot()
    {
        for (var directory = new DirectoryInfo(AppContext.BaseDirectory); directory is not null; directory = directory.Parent)
        {
            if (File.Exists(Path.Combine(directory.FullName, "AasxTemplateTool.sln"))) return directory.FullName;
        }

        throw new DirectoryNotFoundException("Could not locate the repository root.");
    }
}
