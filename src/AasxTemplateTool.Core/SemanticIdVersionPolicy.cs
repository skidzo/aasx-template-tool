namespace AasxTemplateTool.Core;

public enum SemanticIdVersionMode { MajorOnly, MajorAndMinor }

public sealed record SemanticIdCheckResult(bool IsValid, string? DiagnosticCode, string? Message);

public static class SemanticIdVersionPolicy
{
    public static SemanticIdCheckResult Check(string? semanticId, SemanticIdVersionMode mode, int requiredMajorVersion = 1)
    {
        if (string.IsNullOrWhiteSpace(semanticId))
            return new(false, "SEMANTIC-ID-MISSING", "Semantic ID is required by this policy.");
        if (requiredMajorVersion < 0)
            return new(false, "SEMANTIC-ID-POLICY-INVALID", "Required semantic major version must not be negative.");

        var segments = semanticId.TrimEnd('/').Split('/', StringSplitOptions.RemoveEmptyEntries);
        var requiredMajor = requiredMajorVersion.ToString(System.Globalization.CultureInfo.InvariantCulture);
        var isMajorOnly = segments.Length >= 1 && segments[^1] == requiredMajor;
        var hasMajorAndMinor = segments.Length >= 2 && segments[^2] == requiredMajor && IsNumeric(segments[^1]);
        if (mode == SemanticIdVersionMode.MajorOnly && hasMajorAndMinor)
            return new(false, "SEMANTIC-ID-MINOR-VERSION", "Semantic ID must use its major version only.");
        if (mode == SemanticIdVersionMode.MajorOnly && !isMajorOnly)
            return new(false, "SEMANTIC-ID-MAJOR-VERSION-MISMATCH", $"Semantic ID must end in /{requiredMajor}.");
        if (mode == SemanticIdVersionMode.MajorAndMinor && !hasMajorAndMinor)
            return new(false, "SEMANTIC-ID-MINOR-VERSION-MISSING", $"Semantic ID must end in /{requiredMajor}/<minor>.");
        return new(true, null, null);
    }

    private static bool IsNumeric(string value) => value.Length > 0 && value.All(char.IsAsciiDigit);
}
