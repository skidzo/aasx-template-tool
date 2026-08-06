namespace AasxTemplateTool.Core;

public static class ReportSummaryText
{
    public static string Render(ToolReport report) =>
        $"{report.Command}: info={report.Summary.InfoCount}, warning={report.Summary.WarningCount}, error={report.Summary.ErrorCount}";
}
