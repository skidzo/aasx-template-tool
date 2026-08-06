namespace AasxTemplateTool.Core;

public static class PathPolicy
{
    public static bool IsLocalPath(string path)
    {
        if (string.IsNullOrWhiteSpace(path) || path.StartsWith("//", StringComparison.Ordinal) || path.StartsWith("\\", StringComparison.Ordinal)) return false;
        if (Uri.TryCreate(path, UriKind.Absolute, out var uri) && uri.IsAbsoluteUri)
            return uri.IsFile;
        return true;
    }

    public static bool IsDistinctOutput(string output, IEnumerable<string> inputs)
    {
        var destination = Path.GetFullPath(output);
        return inputs.All(input => !string.Equals(destination, Path.GetFullPath(input), StringComparison.Ordinal));
    }
}
