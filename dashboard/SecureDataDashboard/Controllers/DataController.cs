using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using SecureDataDashboard.Data;
using SecureDataDashboard.Services;

namespace SecureDataDashboard.Controllers;

[ApiController]
[Route("api/[controller]")]
[Authorize]
public class DataController : ControllerBase
{
    private readonly DataService _dataService;
    private readonly AppDbContext _db;

    public DataController(DataService dataService, AppDbContext db)
    {
        _dataService = dataService;
        _db = db;
    }

    [HttpGet]
    public async Task<IActionResult> GetData(
        [FromQuery] int page = 1,
        [FromQuery] int pageSize = 20,
        [FromQuery] string? source = null,
        [FromQuery] string? metric = null,
        [FromQuery] bool? anomaliesOnly = false)
    {
        if (page < 1) page = 1;
        if (pageSize < 1) pageSize = 20;
        if (pageSize > 100) pageSize = 100;

        var data = await _dataService.GetDataPagedAsync(
            page, pageSize, source, metric, anomaliesOnly);
        var totalCount = await _dataService.GetTotalCountAsync(
            source, metric, anomaliesOnly);

        return Ok(new
        {
            data,
            page,
            pageSize,
            totalCount,
            totalPages = (int)Math.Ceiling((double)totalCount / pageSize)
        });
    }

    [HttpGet("export")]
    [Authorize(Roles = "analyst,admin")]
    public async Task<IActionResult> ExportData(
        [FromQuery] string? source = null,
        [FromQuery] string? metric = null)
    {
        var query = _db.AggregatedData.AsQueryable();

        if (!string.IsNullOrWhiteSpace(source))
            query = query.Where(d => d.SourceName == source);

        if (!string.IsNullOrWhiteSpace(metric))
            query = query.Where(d => d.MetricName == metric);

        var data = await query
            .OrderByDescending(d => d.AggregatedAt)
            .ToListAsync();

        return Ok(data);
    }

    [HttpGet("sources")]
    public async Task<IActionResult> GetSources()
    {
        var sources = await _db.AggregatedData
            .Select(d => d.SourceName)
            .Distinct()
            .OrderBy(s => s)
            .ToListAsync();

        return Ok(sources);
    }
}
