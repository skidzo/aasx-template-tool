using System.Xml.Linq;

namespace AasxTemplateTool.Tests;

public sealed class PortabilityPolicyTests
{
    [Fact]
    public void Production_projects_do_not_target_windows_desktop()
    {
        var repositoryRoot = FindRepositoryRoot();
        var projects = Directory.GetFiles(Path.Combine(repositoryRoot, "src"), "*.csproj", SearchOption.AllDirectories);
        Assert.NotEmpty(projects);

        foreach (var project in projects)
        {
            var properties = XDocument.Load(project).Descendants()
                .Where(element => element.Name.LocalName is "TargetFramework" or "TargetFrameworks" or "UseWPF" or "UseWindowsForms")
                .Select(element => element.Value.Trim()).ToArray();

            Assert.DoesNotContain(properties, value => value.Contains("-windows", StringComparison.OrdinalIgnoreCase));
            Assert.DoesNotContain(properties, value => string.Equals(value, "true", StringComparison.OrdinalIgnoreCase));
        }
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
