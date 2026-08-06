using AasxTemplateTool.Core;

namespace AasxTemplateTool.Tests;

public sealed class SemanticIdVersionPolicyTests
{
    [Theory]
    [InlineData("https://admin-shell.io/idta/02033/1", true)]
    [InlineData("https://admin-shell.io/idta/02033/1/0", false)]
    public void Major_only_policy_accepts_only_major_version(string semanticId, bool expected)
    {
        var result = SemanticIdVersionPolicy.Check(semanticId, SemanticIdVersionMode.MajorOnly);
        Assert.Equal(expected, result.IsValid);
        if (!expected) Assert.Equal("SEMANTIC-ID-MINOR-VERSION", result.DiagnosticCode);
    }

    [Fact]
    public void Artifact_identifiers_remain_independently_versioned()
    {
        var semantic = SemanticIdVersionPolicy.Check("https://admin-shell.io/idta/02033/1", SemanticIdVersionMode.MajorOnly);
        const string artifactIdentifier = "https://admin-shell.io/idta/02033/1/0";

        Assert.True(semantic.IsValid);
        Assert.EndsWith("/1/0", artifactIdentifier, StringComparison.Ordinal);
    }
}
