using Microsoft.EntityFrameworkCore;
using SecureDataDashboard.Models;

namespace SecureDataDashboard.Data;

public static class DbSeeder
{
    public static async Task SeedAsync(AppDbContext db)
    {
        if (await db.Users.AnyAsync())
            return;

        var users = new List<User>
        {
            new()
            {
                Username = "admin",
                PasswordHash = BCrypt.Net.BCrypt.HashPassword("SecureP@ss123"),
                Role = "admin",
                Email = "admin@securedatapipeline.local",
                IsActive = true,
                CreatedAt = DateTime.UtcNow
            },
            new()
            {
                Username = "analyst",
                PasswordHash = BCrypt.Net.BCrypt.HashPassword("Analyst@123"),
                Role = "analyst",
                Email = "analyst@securedatapipeline.local",
                IsActive = true,
                CreatedAt = DateTime.UtcNow
            },
            new()
            {
                Username = "viewer",
                PasswordHash = BCrypt.Net.BCrypt.HashPassword("Viewer@123"),
                Role = "viewer",
                Email = "viewer@securedatapipeline.local",
                IsActive = true,
                CreatedAt = DateTime.UtcNow
            }
        };

        await db.Users.AddRangeAsync(users);
        await db.SaveChangesAsync();
    }
}
