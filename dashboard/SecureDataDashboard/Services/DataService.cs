using Microsoft.EntityFrameworkCore;
using SecureDataDashboard.Data;
using SecureDataDashboard.Models;

namespace SecureDataDashboard.Services;

public class DataService
{
    private readonly AppDbContext _db;

    public DataService(AppDbContext db)
    {
        _db = db;
    }

    public async Task<DashboardMetrics> GetDashboardMetricsAsync()
    {
        var totalRecords = await _db.AggregatedData.CountAsync();
        var totalSources = await _db.AggregatedData
            .Select(d => d.SourceName)
            .Distinct()
            .CountAsync();
        var anomalyCount = await _db.AggregatedData
            .CountAsync(d => d.IsAnomaly);
        var anomalyRate = totalRecords > 0
            ? (double)anomalyCount / totalRecords * 100.0
            : 0.0;

        var sourceSummaries = await _db.AggregatedData
            .GroupBy(d => d.SourceName)
            .Select(g => new SourceSummary
            {
                SourceName = g.Key,
                RecordCount = g.Count(),
                MetricCount = g.Select(d => d.MetricName).Distinct().Count(),
                AnomalyCount = g.Count(d => d.IsAnomaly)
            })
            .OrderByDescending(s => s.RecordCount)
            .ToListAsync();

        var topAnomalies = await _db.AggregatedData
            .Where(d => d.IsAnomaly)
            .OrderByDescending(d => d.AnomalyScore)
            .Take(10)
            .Select(d => new AnomalySummary
            {
                SourceName = d.SourceName,
                MetricName = d.MetricName,
                Category = d.Category,
                AnomalyScore = d.AnomalyScore ?? 0,
                MetricValue = d.MetricValue,
                AvgValue = d.AvgValue
            })
            .ToListAsync();

        var metricTrends = await _db.AggregatedData
            .GroupBy(d => new { d.SourceName, d.MetricName })
            .Select(g => new MetricTrend
            {
                SourceName = g.Key.SourceName,
                MetricName = g.Key.MetricName,
                TotalValue = g.Sum(d => d.MetricValue),
                AvgValue = g.Average(d => d.MetricValue),
                RecordCount = g.Count()
            })
            .OrderByDescending(t => t.RecordCount)
            .ToListAsync();

        return new DashboardMetrics
        {
            TotalRecords = totalRecords,
            TotalSources = totalSources,
            AnomalyCount = anomalyCount,
            AnomalyRate = anomalyRate,
            SourceSummaries = sourceSummaries,
            TopAnomalies = topAnomalies,
            MetricTrends = metricTrends
        };
    }

    public async Task<List<AggregatedData>> GetDataPagedAsync(
        int page, int pageSize,
        string? source, string? metric, bool? anomaliesOnly)
    {
        var query = BuildFilteredQuery(source, metric, anomaliesOnly);

        return await query
            .OrderByDescending(d => d.AggregatedAt)
            .Skip((page - 1) * pageSize)
            .Take(pageSize)
            .ToListAsync();
    }

    public async Task<int> GetTotalCountAsync(
        string? source, string? metric, bool? anomaliesOnly)
    {
        var query = BuildFilteredQuery(source, metric, anomaliesOnly);
        return await query.CountAsync();
    }

    public async Task<List<PipelineAuditLog>> GetAuditLogsAsync(int limit = 100)
    {
        return await _db.AuditLogs
            .OrderByDescending(l => l.Timestamp)
            .Take(limit)
            .ToListAsync();
    }

    private IQueryable<AggregatedData> BuildFilteredQuery(
        string? source, string? metric, bool? anomaliesOnly)
    {
        var query = _db.AggregatedData.AsQueryable();

        if (!string.IsNullOrWhiteSpace(source))
            query = query.Where(d => d.SourceName == source);

        if (!string.IsNullOrWhiteSpace(metric))
            query = query.Where(d => d.MetricName == metric);

        if (anomaliesOnly == true)
            query = query.Where(d => d.IsAnomaly);

        return query;
    }
}
