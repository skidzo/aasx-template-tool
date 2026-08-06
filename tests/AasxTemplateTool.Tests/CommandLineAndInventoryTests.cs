using System.IO.Compression;
using System.Security.Cryptography;
using System.Text;
using AasxTemplateTool.Core;

namespace AasxTemplateTool.Tests;

public sealed class CommandLineAndInventoryTests
{
    [Theory]
    [InlineData("validate", 1)]
    [InlineData("assess", 1)]
    [InlineData("export-adoc", 1)]
    [InlineData("release-check", 1)]
    [InlineData("diff", 2)]
    public void Parses_supported_commands_with_common_options(string command, int inputCount)
    {
        var arguments = new List<string> { command };
        arguments.AddRange(Enumerable.Range(1, inputCount).Select(number => $"input-{number}.aasx"));
        arguments.AddRange(new[] { "--profile", "profile.json", "--report", "report.json", "--overwrite", "--verbose" });

        Assert.True(CommandLine.TryParse(arguments, out var invocation, out var error), error);
        Assert.NotNull(invocation);
        Assert.Equal(inputCount, invocation.Inputs.Count);
        Assert.Equal("profile.json", invocation.ProfilePath);
        Assert.Equal("report.json", invocation.ReportPath);
        Assert.True(invocation.Overwrite);
        Assert.True(invocation.Verbose);
    }

    [Theory]
    [InlineData("https://example.org/input.aasx")]
    [InlineData("//server/input.aasx")]
    [InlineData(@"\\\\server\\input.aasx")]
    public void Path_policy_rejects_non_local_inputs(string path) => Assert.False(PathPolicy.IsLocalPath(path));

    [Fact]
    public void Path_policy_rejects_report_over_input()
    {
        Assert.False(PathPolicy.IsDistinctOutput("/tmp/input.aasx", new[] { "/tmp/input.aasx" }));
        Assert.True(PathPolicy.IsDistinctOutput("/tmp/report.json", new[] { "/tmp/input.aasx" }));
    }

    [Theory]
    [InlineData(ToolCommand.Validate, true)]
    [InlineData(ToolCommand.Assess, false)]
    [InlineData(ToolCommand.ExportAdoc, false)]
    [InlineData(ToolCommand.Diff, false)]
    [InlineData(ToolCommand.ReleaseCheck, false)]
    public void Command_support_is_explicit(ToolCommand command, bool expected)
        => Assert.Equal(expected, ToolCommandSupport.IsImplemented(command));

    [Fact]
    public void Inventory_is_read_only_and_captures_nested_elements_and_digest()
    {
        var directory = Path.Combine(Path.GetTempPath(), $"aasx-template-tool-{Guid.NewGuid():N}");
        Directory.CreateDirectory(directory);
        var packagePath = Path.Combine(directory, "fixture.aasx");
        CreateFixture(packagePath);
        var before = File.ReadAllBytes(packagePath);

        var result = AasxInventoryReader.Read(packagePath);

        Assert.True(result.IsReadable);
        Assert.Equal(Convert.ToHexString(SHA256.HashData(before)).ToLowerInvariant(), result.Input.Sha256);
        Assert.Single(result.Inventory!.AssetAdministrationShells);
        Assert.Single(result.Inventory.Submodels);
        Assert.Equal(2, result.Inventory.Elements.Count);
        Assert.Contains(result.Inventory.Elements, element => element.CanonicalPath.EndsWith("Process/Parameter", StringComparison.Ordinal));
        Assert.Equal(before, File.ReadAllBytes(packagePath));
        Directory.Delete(directory, recursive: true);
    }

    [Fact]
    public void Inventory_reads_standard_aasx_data_json_environment()
    {
        var directory = Path.Combine(Path.GetTempPath(), $"aasx-template-tool-{Guid.NewGuid():N}");
        Directory.CreateDirectory(directory);
        var packagePath = Path.Combine(directory, "fixture.aasx");
        CreateFixture(packagePath, "aasx/data.json");

        var result = AasxInventoryReader.Read(packagePath);

        Assert.True(result.IsReadable);
        Assert.Single(result.Inventory!.AssetAdministrationShells);
        Assert.Single(result.Inventory.Submodels);
        Directory.Delete(directory, recursive: true);
    }

    [Fact]
    public void Duplicate_identifiable_ids_are_a_distinct_diagnostic()
    {
        var path = Path.GetTempFileName();
        using (var archive = ZipFile.Open(path, ZipArchiveMode.Update))
        {
            var entry = archive.CreateEntry("aasx/data.json");
            using var writer = new StreamWriter(entry.Open());
            writer.Write("{\"submodels\":[{\"id\":\"same\"},{\"id\":\"same\"}]}");
        }
        var result = AasxInventoryReader.Read(path);
        Assert.Contains(result.Findings, finding => finding.Code == "AASX-MODEL-DUPLICATE-ID");
        File.Delete(path);
    }

    [Fact]
    public void Missing_identifiable_id_is_a_distinct_diagnostic()
    {
        var path = Path.GetTempFileName();
        using (var archive = ZipFile.Open(path, ZipArchiveMode.Update))
        {
            var entry = archive.CreateEntry("aasx/data.json");
            using var writer = new StreamWriter(entry.Open());
            writer.Write("{\"submodels\":[{\"idShort\":\"missing-id\"}]}");
        }
        var result = AasxInventoryReader.Read(path);
        Assert.Contains(result.Findings, finding => finding.Code == "AASX-MODEL-ID-MISSING");
        File.Delete(path);
    }

    [Fact]
    public void Duplicate_element_paths_are_a_distinct_diagnostic()
    {
        var path = Path.GetTempFileName();
        using (var archive = ZipFile.Open(path, ZipArchiveMode.Update))
        {
            var entry = archive.CreateEntry("aasx/data.json");
            using var writer = new StreamWriter(entry.Open());
            writer.Write("{\"submodels\":[{\"id\":\"sm-1\",\"submodelElements\":[{\"idShort\":\"x\"},{\"idShort\":\"x\"}]}]}");
        }
        var result = AasxInventoryReader.Read(path);
        Assert.Contains(result.Findings, finding => finding.Code == "AASX-MODEL-DUPLICATE-PATH");
        File.Delete(path);
    }

    [Fact]
    public void Malformed_nested_element_array_is_a_distinct_diagnostic()
    {
        var path = Path.GetTempFileName();
        using (var archive = ZipFile.Open(path, ZipArchiveMode.Update))
        {
            var entry = archive.CreateEntry("aasx/data.json");
            using var writer = new StreamWriter(entry.Open());
            writer.Write("{\"submodels\":[{\"id\":\"sm-1\",\"submodelElements\":[{\"idShort\":\"x\",\"value\":{}}]}]}");
        }
        var result = AasxInventoryReader.Read(path);
        Assert.Contains(result.Findings, finding => finding.Code == "AASX-MODEL-MALFORMED");
        File.Delete(path);
    }

    [Fact]
    public void Malformed_model_array_is_a_distinct_diagnostic()
    {
        var path = Path.GetTempFileName();
        using (var archive = ZipFile.Open(path, ZipArchiveMode.Update))
        {
            var entry = archive.CreateEntry("aasx/data.json");
            using var writer = new StreamWriter(entry.Open());
            writer.Write("{\"submodels\":{}}");
        }
        var result = AasxInventoryReader.Read(path);
        Assert.Contains(result.Findings, finding => finding.Code == "AASX-MODEL-MALFORMED");
        File.Delete(path);
    }

    [Fact]
    public void Empty_environment_is_an_unsupported_model_diagnostic()
    {
        var path = Path.GetTempFileName();
        using (var archive = ZipFile.Open(path, ZipArchiveMode.Update))
        {
            var entry = archive.CreateEntry("aasx/data.json");
            using var writer = new StreamWriter(entry.Open());
            writer.Write("{}");
        }
        var result = AasxInventoryReader.Read(path);
        Assert.Contains(result.Findings, finding => finding.Code == "AASX-MODEL-UNSUPPORTED");
        File.Delete(path);
    }

    [Fact]
    public void Corrupt_input_is_an_input_diagnostic()
    {
        var path = Path.GetTempFileName();
        File.WriteAllText(path, "not a zip");

        var result = AasxInventoryReader.Read(path);

        Assert.False(result.IsReadable);
        Assert.Contains(result.Findings, finding => finding.Code == "AASX-ZIP-INVALID");
        File.Delete(path);
    }

    private static void CreateFixture(string path, string environmentPath = "aasx/aasenv.json")
    {
        const string environment = """
{
  "assetAdministrationShells": [{ "id": "aas-1", "idShort": "Template", "assetInformation": { "assetKind": "Type" } }],
  "submodels": [{ "id": "sm-1", "idShort": "ProcessData", "semanticId": { "keys": [{ "value": "https://example.org/submodel/1" }] }, "submodelElements": [{ "idShort": "Process", "modelType": "SubmodelElementCollection", "value": [{ "idShort": "Parameter", "modelType": "Property", "semanticId": { "keys": [{ "value": "https://example.org/parameter/1" }] } }] }] }],
  "conceptDescriptions": [{ "id": "cd-1" }]
}
""";
        using var archive = ZipFile.Open(path, ZipArchiveMode.Create);
        var entry = archive.CreateEntry(environmentPath);
        using var writer = new StreamWriter(entry.Open(), Encoding.UTF8);
        writer.Write(environment);
    }
}
