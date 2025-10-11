using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using SecureDataDashboard.Data;
using SecureDataDashboard.Services;

namespace SecureDataDashboard.Controllers;

[ApiController]
[Route("api/[controller]")]
[Authorize(Roles = "admin")]
public class AdminController : ControllerBase
{
    private readonly AppDbContext _db;
    private readonly DataService _dataService;

    public AdminController(AppDbContext db, DataService dataService)
    {
        _db = db;
        _dataService = dataService;
    }

    [HttpGet("users")]
    public async Task<IActionResult> GetUsers()
    {
        var users = await _db.Users
            .Select(u => new
            {
                u.Id,
                u.Username,
                u.Role,
                u.Email,
                u.IsActive,
                u.CreatedAt,
                u.LastLogin
            })
            .OrderBy(u => u.Username)
            .ToListAsync();

        return Ok(users);
    }

    [HttpDelete("users/{id}")]
    public async Task<IActionResult> DeactivateUser(int id)
    {
        var user = await _db.Users.FindAsync(id);

        if (user is null)
            return NotFound(new { message = "User not found." });

        user.IsActive = false;
        await _db.SaveChangesAsync();

        return Ok(new { message = $"User '{user.Username}' has been deactivated." });
    }

    [HttpGet("audit")]
    public async Task<IActionResult> GetAuditLogs([FromQuery] int limit = 100)
    {
        var logs = await _dataService.GetAuditLogsAsync(limit);
        return Ok(logs);
    }
}
