using System.Diagnostics;

namespace SecureDataDashboard.Middleware;

public class AuditMiddleware : IMiddleware
{
    private readonly ILogger<AuditMiddleware> _logger;

    public AuditMiddleware(ILogger<AuditMiddleware> logger)
    {
        _logger = logger;
    }

    public async Task InvokeAsync(HttpContext context, RequestDelegate next)
    {
        var stopwatch = Stopwatch.StartNew();
        var method = context.Request.Method;
        var path = context.Request.Path;
        var user = context.User.Identity?.Name ?? "anonymous";

        try
        {
            await next(context);
        }
        finally
        {
            stopwatch.Stop();
            var statusCode = context.Response.StatusCode;
            var duration = stopwatch.ElapsedMilliseconds;

            _logger.LogInformation(
                "API Request: {Method} {Path} | User: {User} | Status: {StatusCode} | Duration: {Duration}ms",
                method, path, user, statusCode, duration);
        }
    }
}
