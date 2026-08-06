using System.Security.Cryptography;
using System.IO.Compression;
using System.Text.Json;

namespace AasxTemplateTool.Core;

public sealed record PackagePart(string Path, long Length);
public sealed record InventoriedAas(string Id, string? IdShort, string? AssetKind);
public sealed record InventoriedSubmodel(string Id, string? IdShort, string? SemanticId, string CanonicalPath);
public sealed record InventoriedElement(string CanonicalPath, string? IdShort, string? ModelType, string? SemanticId);
public sealed record PackageInventory(
    IReadOnlyList<PackagePart> Parts,
    IReadOnlyList<InventoriedAas> AssetAdministrationShells,
    IReadOnlyList<InventoriedSubmodel> Submodels,
    IReadOnlyList<InventoriedElement> Elements,
    IReadOnlyList<string> ConceptDescriptionIds);

public sealed record InventoryResult(InputProvenance Input, PackageInventory? Inventory, IReadOnlyList<Finding> Findings)
{
    public bool IsReadable => Inventory is not null && Findings.All(finding => finding.Severity != FindingSeverity.Error);
}

public static class AasxInventoryReader
{
    public static InventoryResult Read(string inputPath)
    {
        var fullPath = Path.GetFullPath(inputPath);
        if (!File.Exists(fullPath)) return Failure(fullPath, "AASX-INPUT-NOT-FOUND", "Input file does not exist.");

        var input = new InputProvenance(fullPath, ComputeSha256(fullPath));
        try
        {
            using var stream = new FileStream(fullPath, FileMode.Open, FileAccess.Read, FileShare.Read);
            using var archive = new ZipArchive(stream, ZipArchiveMode.Read, leaveOpen: false);
            var parts = archive.Entries.OrderBy(entry => entry.FullName, StringComparer.Ordinal)
                .Select(entry => new PackagePart(entry.FullName, entry.Length)).ToArray();
            var environmentEntry = archive.Entries
                .Where(entry => entry.FullName.EndsWith("aasenv.json", StringComparison.OrdinalIgnoreCase))
                .OrderBy(entry => entry.FullName, StringComparer.Ordinal).FirstOrDefault()
                ?? archive.Entries
                    .Where(entry => string.Equals(entry.FullName, "aasx/data.json", StringComparison.OrdinalIgnoreCase))
                    .OrderBy(entry => entry.FullName, StringComparer.Ordinal).FirstOrDefault();
            if (environmentEntry is null)
                return Failure(input, "AASX-ENV-MISSING", "Package contains neither aasenv.json nor aasx/data.json environment data.", parts);

            using var environmentStream = environmentEntry.Open();
            using var document = JsonDocument.Parse(environmentStream);
            if (document.RootElement.ValueKind != JsonValueKind.Object)
                return Failure(input, "AASX-ENV-MALFORMED", "AAS environment JSON must be an object.", parts);

            if (!HasValidArrayShape(document.RootElement))
                return Failure(input, "AASX-MODEL-MALFORMED", "AAS environment model arrays are malformed.", parts);
            var inventory = BuildInventory(document.RootElement, parts);
            if (inventory.AssetAdministrationShells.Any(item => item.Id == "<missing-id>") || inventory.Submodels.Any(item => item.Id == "<missing-id>") || inventory.ConceptDescriptionIds.Any(item => item == "<missing-id>"))
                return Failure(input, "AASX-MODEL-ID-MISSING", "An identifiable AAS model object is missing its id.", parts);
            var duplicateId = inventory.AssetAdministrationShells.Select(item => item.Id).Concat(inventory.Submodels.Select(item => item.Id)).Concat(inventory.ConceptDescriptionIds).GroupBy(id => id, StringComparer.Ordinal).FirstOrDefault(group => group.Count() > 1);
            if (duplicateId is not null)
                return Failure(input, "AASX-MODEL-DUPLICATE-ID", $"Duplicate identifiable id: {duplicateId.Key}.", parts);
            var duplicatePath = inventory.Elements.GroupBy(element => element.CanonicalPath, StringComparer.Ordinal).FirstOrDefault(group => group.Count() > 1);
            if (duplicatePath is not null)
                return Failure(input, "AASX-MODEL-DUPLICATE-PATH", $"Duplicate canonical element path: {duplicatePath.Key}.", parts);
            if (inventory.AssetAdministrationShells.Count == 0 && inventory.Submodels.Count == 0)
                return Failure(input, "AASX-MODEL-UNSUPPORTED", "AAS environment contains no AssetAdministrationShell or Submodel.", parts);
            return new InventoryResult(input, inventory, Array.Empty<Finding>());
        }
        catch (InvalidDataException)
        {
            return Failure(input, "AASX-ZIP-INVALID", "Input is not a readable AASX ZIP package.");
        }
        catch (JsonException)
        {
            return Failure(input, "AASX-ENV-MALFORMED", "AAS environment JSON is malformed.");
        }
        catch (IOException exception)
        {
            return Failure(input, "AASX-INPUT-UNREADABLE", exception.Message);
        }
    }

    private static bool HasValidArrayShape(JsonElement root)
    {
        foreach (var property in new[] { "assetAdministrationShells", "submodels", "conceptDescriptions" })
            if (root.TryGetProperty(property, out var value) && value.ValueKind != JsonValueKind.Array) return false;
        foreach (var submodel in ReadArray(root, "submodels"))
            if (!HasValidElementShape(ReadArray(submodel, "submodelElements"))) return false;
        return true;
    }

    private static bool HasValidElementShape(IEnumerable<JsonElement> elements)
    {
        foreach (var element in elements)
        {
            foreach (var property in new[] { "value", "submodelElements" })
                if (element.TryGetProperty(property, out var value) && value.ValueKind != JsonValueKind.Array) return false;
            if (!HasValidElementShape(ReadArray(element, "value").Concat(ReadArray(element, "submodelElements")))) return false;
        }
        return true;
    }

    private static PackageInventory BuildInventory(JsonElement root, IReadOnlyList<PackagePart> parts)
    {
        var shells = ReadArray(root, "assetAdministrationShells").Select(shell => new InventoriedAas(
            ReadString(shell, "id") ?? "<missing-id>", ReadString(shell, "idShort"), ReadString(shell, "assetInformation", "assetKind"))).OrderBy(shell => shell.Id, StringComparer.Ordinal).ToArray();
        var submodels = ReadArray(root, "submodels").Select(submodel =>
        {
            var id = ReadString(submodel, "id") ?? "<missing-id>";
            return new InventoriedSubmodel(id, ReadString(submodel, "idShort"), ReadReference(submodel, "semanticId"), $"submodels/{Escape(id)}");
        }).OrderBy(submodel => submodel.Id, StringComparer.Ordinal).ToArray();
        var elements = new List<InventoriedElement>();
        foreach (var submodel in ReadArray(root, "submodels").OrderBy(item => ReadString(item, "id"), StringComparer.Ordinal))
        {
            var submodelId = ReadString(submodel, "id") ?? "<missing-id>";
            VisitElements(ReadArray(submodel, "submodelElements"), $"submodels/{Escape(submodelId)}/elements", elements);
        }
        var conceptDescriptions = ReadArray(root, "conceptDescriptions").Select(item => ReadString(item, "id") ?? "<missing-id>").OrderBy(id => id, StringComparer.Ordinal).ToArray();
        return new PackageInventory(parts, shells, submodels, elements.OrderBy(element => element.CanonicalPath, StringComparer.Ordinal).ToArray(), conceptDescriptions);
    }

    private static void VisitElements(IEnumerable<JsonElement> values, string parentPath, ICollection<InventoriedElement> result)
    {
        var index = 0;
        foreach (var element in values)
        {
            var idShort = ReadString(element, "idShort");
            var segment = idShort is { Length: > 0 } ? Escape(idShort) : $"@{index}";
            var path = $"{parentPath}/{segment}";
            var modelType = ReadModelType(element);
            result.Add(new InventoriedElement(path, idShort, modelType, ReadReference(element, "semanticId")));
            VisitElements(ReadArray(element, "value").Concat(ReadArray(element, "submodelElements")), path, result);
            index++;
        }
    }

    private static IEnumerable<JsonElement> ReadArray(JsonElement element, string property)
        => element.TryGetProperty(property, out var value) && value.ValueKind == JsonValueKind.Array ? value.EnumerateArray().ToArray() : Array.Empty<JsonElement>();

    private static string? ReadString(JsonElement element, params string[] properties)
    {
        var current = element;
        foreach (var property in properties)
        {
            if (!current.TryGetProperty(property, out current)) return null;
        }
        return current.ValueKind == JsonValueKind.String ? current.GetString() : null;
    }

    private static string? ReadModelType(JsonElement element)
        => element.TryGetProperty("modelType", out var value)
            ? value.ValueKind == JsonValueKind.String ? value.GetString() : ReadString(value, "name")
            : null;

    private static string? ReadReference(JsonElement element, string property)
    {
        if (!element.TryGetProperty(property, out var reference) || reference.ValueKind != JsonValueKind.Object) return null;
        if (!reference.TryGetProperty("keys", out var keys) || keys.ValueKind != JsonValueKind.Array) return null;
        return keys.EnumerateArray().Select(key => ReadString(key, "value")).FirstOrDefault(value => !string.IsNullOrWhiteSpace(value));
    }

    private static string Escape(string value) => value.Replace("~", "~0", StringComparison.Ordinal).Replace("/", "~1", StringComparison.Ordinal);
    private static string ComputeSha256(string path)
    {
        using var hash = SHA256.Create();
        using var stream = new FileStream(path, FileMode.Open, FileAccess.Read, FileShare.Read);
        return Convert.ToHexString(hash.ComputeHash(stream)).ToLowerInvariant();
    }
    private static InventoryResult Failure(string path, string code, string message) => Failure(new InputProvenance(path, string.Empty), code, message, Array.Empty<PackagePart>());
    private static InventoryResult Failure(InputProvenance input, string code, string message, IReadOnlyList<PackagePart>? parts = null)
        => new(input, null, new[] { new Finding(code, FindingSeverity.Error, message, new CanonicalLocation(input.Path), new Dictionary<string, string> { ["inputSha256"] = input.Sha256 }) });
}
