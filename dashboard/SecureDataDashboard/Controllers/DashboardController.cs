using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using SecureDataDashboard.Services;

namespace SecureDataDashboard.Controllers;

[ApiController]
[Route("api/[controller]")]
[Authorize]
public class DashboardController : ControllerBase
{
    private readonly DataService _dataService;

    public DashboardController(DataService dataService)
    {
        _dataService = dataService;
    }

    [HttpGet("summary")]
    public async Task<IActionResult> GetSummary()
    {
        var metrics = await _dataService.GetDashboardMetricsAsync();
        return Ok(metrics);
    }

    [HttpGet("anomalies")]
    [Authorize(Roles = "analyst,admin")]
    public async Task<IActionResult> GetAnomalies()
    {
        var metrics = await _dataService.GetDashboardMetricsAsync();
        return Ok(metrics.TopAnomalies);
    }
}
