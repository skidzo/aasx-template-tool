using AasxTemplateTool.Core;

var arguments = args.ToList();

if (arguments.Count == 1 && arguments[0] == "--version")
{
    Console.WriteLine($"{ToolMetadata.Name} {ToolMetadata.Version}");
    return (int)ExitCode.Success;
}

Console.Error.WriteLine($"{ToolMetadata.Name}: implementation bootstrap only");
Console.Error.WriteLine("Available commands will be added through the approved OpenSpec change.");
return (int)ExitCode.InvalidInvocation;
