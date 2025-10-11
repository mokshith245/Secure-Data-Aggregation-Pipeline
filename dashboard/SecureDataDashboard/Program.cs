using System.Text;
using Microsoft.AspNetCore.Authentication.JwtBearer;
using Microsoft.EntityFrameworkCore;
using Microsoft.IdentityModel.Tokens;
using SecureDataDashboard.Data;
using SecureDataDashboard.Middleware;
using SecureDataDashboard.Services;

var builder = WebApplication.CreateBuilder(args);

// ── Database ──
var dbPath = Path.Combine(Directory.GetCurrentDirectory(), "..", "..", "pipeline_data.db");
builder.Services.AddDbContext<AppDbContext>(options =>
    options.UseSqlite($"Data Source={dbPath}"));

// ── Authentication ──
var jwtKey = builder.Configuration["Jwt:Key"] ?? "YourSuperSecretJWTKey_ChangeInProduction!2024";
var jwtIssuer = builder.Configuration["Jwt:Issuer"] ?? "SecureDataDashboard";
var jwtAudience = builder.Configuration["Jwt:Audience"] ?? "DashboardUsers";

builder.Services.AddAuthentication(JwtBearerDefaults.AuthenticationScheme)
    .AddJwtBearer(options =>
    {
        options.TokenValidationParameters = new TokenValidationParameters
        {
            ValidateIssuer = true,
            ValidateAudience = true,
            ValidateLifetime = true,
            ValidateIssuerSigningKey = true,
            ValidIssuer = jwtIssuer,
            ValidAudience = jwtAudience,
            IssuerSigningKey = new SymmetricSecurityKey(Encoding.UTF8.GetBytes(jwtKey))
        };
    });

builder.Services.AddAuthorization();

// ── Services ──
builder.Services.AddScoped<AuthService>();
builder.Services.AddScoped<DataService>();
builder.Services.AddTransient<AuditMiddleware>();
builder.Services.AddControllers();

var app = builder.Build();

// ── Initialize Database ──
using (var scope = app.Services.CreateScope())
{
    var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();
    db.Database.EnsureCreated();
    await DbSeeder.SeedAsync(db);
}

// ── Middleware Pipeline ──
app.UseStaticFiles();
app.UseMiddleware<AuditMiddleware>();
app.UseAuthentication();
app.UseAuthorization();
app.MapControllers();

// Fallback to index.html for SPA
app.MapFallbackToFile("index.html");

app.Run();
