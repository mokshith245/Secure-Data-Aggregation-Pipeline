namespace SecureDataDashboard.Models;

public class AggregatedData
{
    public int Id { get; set; }
    public string SourceName { get; set; } = string.Empty;
    public string? Category { get; set; }
    public string MetricName { get; set; } = string.Empty;
    public double MetricValue { get; set; }
    public int RecordCount { get; set; }
    public double? MinValue { get; set; }
    public double? MaxValue { get; set; }
    public double? AvgValue { get; set; }
    public double? StdDev { get; set; }
    public double? P50 { get; set; }
    public double? P95 { get; set; }
    public double? P99 { get; set; }
    public DateTime? TimeWindowStart { get; set; }
    public DateTime? TimeWindowEnd { get; set; }
    public bool IsAnomaly { get; set; }
    public double? AnomalyScore { get; set; }
    public DateTime AggregatedAt { get; set; } = DateTime.UtcNow;
}
