namespace SecureDataDashboard.Models;

public class DashboardMetrics
{
    public int TotalRecords { get; set; }
    public int TotalSources { get; set; }
    public int AnomalyCount { get; set; }
    public double AnomalyRate { get; set; }
    public List<SourceSummary> SourceSummaries { get; set; } = new();
    public List<AnomalySummary> TopAnomalies { get; set; } = new();
    public List<MetricTrend> MetricTrends { get; set; } = new();
}

public class SourceSummary
{
    public string SourceName { get; set; } = string.Empty;
    public int RecordCount { get; set; }
    public int MetricCount { get; set; }
    public int AnomalyCount { get; set; }
}

public class AnomalySummary
{
    public string SourceName { get; set; } = string.Empty;
    public string MetricName { get; set; } = string.Empty;
    public string? Category { get; set; }
    public double AnomalyScore { get; set; }
    public double MetricValue { get; set; }
    public double? AvgValue { get; set; }
}

public class MetricTrend
{
    public string SourceName { get; set; } = string.Empty;
    public string MetricName { get; set; } = string.Empty;
    public double TotalValue { get; set; }
    public double AvgValue { get; set; }
    public int RecordCount { get; set; }
}

public class PipelineAuditLog
{
    public int Id { get; set; }
    public DateTime Timestamp { get; set; }
    public string Operation { get; set; } = string.Empty;
    public string Component { get; set; } = string.Empty;
    public string? SourceName { get; set; }
    public int? RecordCount { get; set; }
    public string Status { get; set; } = string.Empty;
    public double? DurationMs { get; set; }
    public string? Details { get; set; }
    public string? ErrorMessage { get; set; }
}
