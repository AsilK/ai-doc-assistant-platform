using System.ComponentModel.DataAnnotations;

namespace DocumentAdviser.Core.Entities;

public class Document
{
    public Guid Id { get; set; } = Guid.NewGuid();
    
    public Guid OwnerId { get; set; }
    public User? Owner { get; set; }

    [Required]
    public string Filename { get; set; } = string.Empty;

    public string FilePath { get; set; } = string.Empty;
    public string ContentType { get; set; } = string.Empty;
    public long SizeBytes { get; set; }

    // RAG Status
    public bool IsProcessed { get; set; }
    public string? ProcessingError { get; set; }
    public int ChunkCount { get; set; }

    public DateTime UploadedAt { get; set; } = DateTime.UtcNow;
}
