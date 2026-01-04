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
public class DocumentsController : ControllerBase
{
    private readonly AppDbContext _context;
    private readonly IAiServiceClient _aiServiceClient;
    
    public DocumentsController(AppDbContext context, IAiServiceClient aiServiceClient)
    {
        _context = context;
        _aiServiceClient = aiServiceClient;
    }

    [HttpPost]
    public async Task<IActionResult> Upload(IFormFile file)
    {
        var userId = Guid.Parse(User.FindFirst(ClaimTypes.NameIdentifier)?.Value!);
        
        // Save file to disk mock
        var uploadsDir = Path.Combine(Directory.GetCurrentDirectory(), "uploads");
        Directory.CreateDirectory(uploadsDir);
        var filePath = Path.Combine(uploadsDir, Guid.NewGuid() + Path.GetExtension(file.FileName));
        
        using (var stream = new FileStream(filePath, FileMode.Create))
        {
            await file.CopyToAsync(stream);
        }

        var document = new Document
        {
            OwnerId = userId,
            Filename = file.FileName,
            FilePath = filePath,
            ContentType = file.ContentType,
            SizeBytes = file.Length,
            IsProcessed = false,
            ProcessingError = null
        };

        _context.Documents.Add(document);
        await _context.SaveChangesAsync();

        // Enqueue for processing by Python service
        var processSuccess = await _aiServiceClient.ProcessDocumentAsync(document);
        if (!processSuccess)
        {
            document.ProcessingError = "Failed to submit for processing";
            await _context.SaveChangesAsync();
        }

        return Ok(document);
    }

    [HttpGet]
    public async Task<IActionResult> List()
    {
        var userId = Guid.Parse(User.FindFirst(ClaimTypes.NameIdentifier)?.Value!);
        var docs = await _context.Documents.Where(d => d.OwnerId == userId).ToListAsync();
        return Ok(docs);
    }
}
