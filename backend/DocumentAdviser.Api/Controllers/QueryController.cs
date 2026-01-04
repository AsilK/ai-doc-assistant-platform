using DocumentAdviser.Api.Data;
using DocumentAdviser.Core.Entities;
using DocumentAdviser.Core.Interfaces;
using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using System.Security.Claims;

namespace DocumentAdviser.Api.Controllers;

[Authorize]
[ApiController]
[Route("api/[controller]")]
public class QueryController : ControllerBase
{
    private readonly AppDbContext _context;
    private readonly IAiServiceClient _aiServiceClient;

    public QueryController(AppDbContext context, IAiServiceClient aiServiceClient)
    {
        _context = context;
        _aiServiceClient = aiServiceClient;
    }

    public record QueryRequest(string Text, Guid[]? DocumentIds = null);
    public record QueryResponse(Guid LogId, string Answer);

    [HttpPost]
    public async Task<IActionResult> Query([FromBody] QueryRequest request)
    {
        var userId = Guid.Parse(User.FindFirst(ClaimTypes.NameIdentifier)?.Value!);
        var user = await _context.Users.FindAsync(userId);
        
        // 1. Validate documents access (security)
        if (request.DocumentIds != null && request.DocumentIds.Any())
        {
            var userDocs = await _context.Documents
                .Where(d => d.OwnerId == userId && request.DocumentIds.Contains(d.Id))
                .Select(d => d.Id)
                .ToListAsync();
            
            if (userDocs.Count != request.DocumentIds.Length)
                return BadRequest("Access denied to one or more requested documents.");
        }

        // 2. Query AI
        var startTime = DateTime.UtcNow;
        var answer = await _aiServiceClient.QueryAsync(
            request.Text, 
            request.DocumentIds ?? Array.Empty<Guid>(), 
            model: user?.OptInPaidModels == true ? "gpt-4" : "ollama",
            language: user?.PreferredLanguage ?? "en"
        );
        var duration = (DateTime.UtcNow - startTime).TotalMilliseconds;

        // 3. Log functionality (Measurable)
        var log = new QueryLog
        {
            UserId = userId,
            QueryText = request.Text,
            ResponseText = answer.Length > 2000 ? answer.Substring(0, 2000) : answer, // Truncate for log if needed
            ModelUsed = user?.OptInPaidModels == true ? "gpt-4" : "ollama",
            DurationMs = duration,
            HasCitations = answer.Contains("Source") || answer.Contains("Kaynak"),
            CreatedAt = DateTime.UtcNow
            // Cost calculation logic would go here
        };
        _context.QueryLogs.Add(log);
        await _context.SaveChangesAsync();

        return Ok(new QueryResponse(log.Id, answer));
    }
}
