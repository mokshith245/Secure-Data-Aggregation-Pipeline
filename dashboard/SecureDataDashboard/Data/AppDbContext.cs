using Microsoft.EntityFrameworkCore;
using SecureDataDashboard.Models;

namespace SecureDataDashboard.Data;

public class AppDbContext : DbContext
{
    public AppDbContext(DbContextOptions<AppDbContext> options) : base(options) { }

    public DbSet<User> Users => Set<User>();
    public DbSet<AggregatedData> AggregatedData => Set<AggregatedData>();
    public DbSet<PipelineAuditLog> AuditLogs => Set<PipelineAuditLog>();

    protected override void OnModelCreating(ModelBuilder modelBuilder)
    {
        base.OnModelCreating(modelBuilder);

        // --- User → "users" table ---
        modelBuilder.Entity<User>(entity =>
        {
            entity.ToTable("users");
            entity.HasKey(e => e.Id);
            entity.Property(e => e.Id).HasColumnName("id");
            entity.Property(e => e.Username).HasColumnName("username");
            entity.Property(e => e.PasswordHash).HasColumnName("password_hash");
            entity.Property(e => e.Role).HasColumnName("role");
            entity.Property(e => e.Email).HasColumnName("email");
            entity.Property(e => e.IsActive).HasColumnName("is_active");
            entity.Property(e => e.CreatedAt).HasColumnName("created_at");
            entity.Property(e => e.LastLogin).HasColumnName("last_login");
        });

        // --- AggregatedData → "aggregated_data" table ---
        modelBuilder.Entity<AggregatedData>(entity =>
        {
            entity.ToTable("aggregated_data");
            entity.HasKey(e => e.Id);
            entity.Property(e => e.Id).HasColumnName("id");
            entity.Property(e => e.SourceName).HasColumnName("source_name");
            entity.Property(e => e.Category).HasColumnName("category");
            entity.Property(e => e.MetricName).HasColumnName("metric_name");
            entity.Property(e => e.MetricValue).HasColumnName("metric_value");
            entity.Property(e => e.RecordCount).HasColumnName("record_count");
            entity.Property(e => e.MinValue).HasColumnName("min_value");
            entity.Property(e => e.MaxValue).HasColumnName("max_value");
            entity.Property(e => e.AvgValue).HasColumnName("avg_value");
            entity.Property(e => e.StdDev).HasColumnName("std_dev");
            entity.Property(e => e.P50).HasColumnName("p50");
            entity.Property(e => e.P95).HasColumnName("p95");
            entity.Property(e => e.P99).HasColumnName("p99");
            entity.Property(e => e.TimeWindowStart).HasColumnName("time_window_start");
            entity.Property(e => e.TimeWindowEnd).HasColumnName("time_window_end");
            entity.Property(e => e.IsAnomaly).HasColumnName("is_anomaly");
            entity.Property(e => e.AnomalyScore).HasColumnName("anomaly_score");
            entity.Property(e => e.AggregatedAt).HasColumnName("aggregated_at");
        });

        // --- PipelineAuditLog → "pipeline_audit_log" table ---
        modelBuilder.Entity<PipelineAuditLog>(entity =>
        {
            entity.ToTable("pipeline_audit_log");
            entity.HasKey(e => e.Id);
            entity.Property(e => e.Id).HasColumnName("id");
            entity.Property(e => e.Timestamp).HasColumnName("timestamp");
            entity.Property(e => e.Operation).HasColumnName("operation");
            entity.Property(e => e.Component).HasColumnName("component");
            entity.Property(e => e.SourceName).HasColumnName("source_name");
            entity.Property(e => e.RecordCount).HasColumnName("record_count");
            entity.Property(e => e.Status).HasColumnName("status");
            entity.Property(e => e.DurationMs).HasColumnName("duration_ms");
            entity.Property(e => e.Details).HasColumnName("details");
            entity.Property(e => e.ErrorMessage).HasColumnName("error_message");
        });
    }
}
