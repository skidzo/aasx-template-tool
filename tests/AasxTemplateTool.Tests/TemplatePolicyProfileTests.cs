using AasxTemplateTool.Core;

namespace AasxTemplateTool.Tests;

public sealed class TemplatePolicyProfileTests
{
    [Fact]
    public void Major_only_profile_accepts_semantic_id_without_minor_version()
    {
        var path = Path.GetTempFileName();
        File.WriteAllText(path, """
{ "schemaVersion": "1.0", "id": "idta-02033", "version": "1.0", "semanticIdPolicy": { "versionMode": "major-only", "majorVersion": 1 } }
""");
        var profile = TemplatePolicyProfileReader.Read(path);
        var inventory = new PackageInventory(Array.Empty<PackagePart>(), Array.Empty<InventoriedAas>(), new[] { new InventoriedSubmodel("sm", "SM", "https://admin-shell.io/idta/02033/1", "submodels/sm") }, Array.Empty<InventoriedElement>(), Array.Empty<string>());

        Assert.NotNull(profile.Profile);
        Assert.Empty(profile.Findings);
        Assert.Empty(TemplatePolicyProfileReader.ValidateSemanticIds(profile.Profile!, inventory, "fixture.aasx"));
        File.Delete(path);
    }

    [Fact]
    public void Major_only_profile_rejects_semantic_id_with_minor_version()
    {
        var profile = new TemplatePolicyProfile("idta-02033", "1.0", new SemanticIdPolicy(SemanticIdVersionMode.MajorOnly, 1), new ProfileProvenance("idta-02033", "1.0", "digest"));
        var inventory = new PackageInventory(Array.Empty<PackagePart>(), Array.Empty<InventoriedAas>(), Array.Empty<InventoriedSubmodel>(), new[] { new InventoriedElement("submodels/sm/elements/property", "property", "Property", "https://admin-shell.io/idta/02033/1/0") }, Array.Empty<string>());

        var findings = TemplatePolicyProfileReader.ValidateSemanticIds(profile, inventory, "fixture.aasx");

        var finding = Assert.Single(findings);
        Assert.Equal("SEMANTIC-ID-MINOR-VERSION", finding.Code);
    }
}
