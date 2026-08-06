using System.Security.Cryptography;
using System.Text.Json;

namespace AasxTemplateTool.Core;

public sealed record SemanticIdPolicy(SemanticIdVersionMode VersionMode, int MajorVersion);
public sealed record TemplatePolicyProfile(string Identifier, string Version, SemanticIdPolicy SemanticIdPolicy, ProfileProvenance Provenance);
public sealed record ProfileLoadResult(TemplatePolicyProfile? Profile, IReadOnlyList<Finding> Findings);

public static class TemplatePolicyProfileReader
{
    public static ProfileLoadResult Read(string path)
    {
        var fullPath = Path.GetFullPath(path);
        if (!File.Exists(fullPath)) return Failure(fullPath, "PROFILE-NOT-FOUND", "Profile file does not exist.");
        try
        {
            var content = File.ReadAllBytes(fullPath);
            using var document = JsonDocument.Parse(content);
            var root = document.RootElement;
            if (ReadString(root, "schemaVersion") != "1.0") return Failure(fullPath, "PROFILE-SCHEMA-UNSUPPORTED", "Profile schemaVersion must be 1.0.");
            var identifier = ReadString(root, "id"); var version = ReadString(root, "version");
            if (string.IsNullOrWhiteSpace(identifier) || string.IsNullOrWhiteSpace(version)) return Failure(fullPath, "PROFILE-METADATA-MISSING", "Profile requires id and version.");
            if (!root.TryGetProperty("semanticIdPolicy", out var policy)) return Failure(fullPath, "PROFILE-SEMANTIC-POLICY-MISSING", "Profile requires semanticIdPolicy.");
            var mode = ReadString(policy, "versionMode") switch { "major-only" => SemanticIdVersionMode.MajorOnly, "major-and-minor" => SemanticIdVersionMode.MajorAndMinor, _ => (SemanticIdVersionMode?)null };
            if (mode is null || !policy.TryGetProperty("majorVersion", out var major) || !major.TryGetInt32(out var majorVersion) || majorVersion < 0)
                return Failure(fullPath, "PROFILE-SEMANTIC-POLICY-INVALID", "semanticIdPolicy requires supported versionMode and non-negative majorVersion.");
            var digest = Convert.ToHexString(SHA256.HashData(content)).ToLowerInvariant();
            var provenance = new ProfileProvenance(identifier, version, digest);
            return new(new TemplatePolicyProfile(identifier, version, new SemanticIdPolicy(mode.Value, majorVersion), provenance), Array.Empty<Finding>());
        }
        catch (JsonException) { return Failure(fullPath, "PROFILE-MALFORMED", "Profile JSON is malformed."); }
    }

    public static IReadOnlyList<Finding> ValidateSemanticIds(TemplatePolicyProfile profile, PackageInventory inventory, string packagePath)
    {
        var findings = new List<Finding>();
        foreach (var subject in inventory.Submodels.Select(item => (item.SemanticId, item.CanonicalPath)).Concat(inventory.Elements.Select(item => (item.SemanticId, item.CanonicalPath))))
        {
            if (subject.SemanticId is null) continue;
            var result = SemanticIdVersionPolicy.Check(subject.SemanticId, profile.SemanticIdPolicy.VersionMode, profile.SemanticIdPolicy.MajorVersion);
            if (!result.IsValid) findings.Add(new Finding(result.DiagnosticCode!, FindingSeverity.Error, result.Message!, new CanonicalLocation(packagePath, ElementPath: subject.CanonicalPath), new Dictionary<string, string> { ["semanticId"] = subject.SemanticId, ["profile"] = profile.Identifier }));
        }
        return findings.OrderBy(finding => finding.Location.ElementPath, StringComparer.Ordinal).ToArray();
    }

    private static string? ReadString(JsonElement element, string property) => element.TryGetProperty(property, out var value) && value.ValueKind == JsonValueKind.String ? value.GetString() : null;
    private static ProfileLoadResult Failure(string path, string code, string message) => new(null, new[] { new Finding(code, FindingSeverity.Error, message, new CanonicalLocation(path)) });
}
