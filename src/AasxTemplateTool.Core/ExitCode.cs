namespace AasxTemplateTool.Core;

public enum ExitCode
{
    Success = 0,
    PolicyFailure = 10,
    InvalidInvocation = 20,
    InputFailure = 21,
    ProfileFailure = 22,
    OutputCollision = 23,
    CompatibilityDivergence = 24,
    InternalFailure = 70
}
