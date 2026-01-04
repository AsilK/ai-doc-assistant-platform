namespace DocumentAdviser.Core.Entities;

public class QueryLog
{
    public Guid Id { get; set; } = Guid.NewGuid();
    
    public Guid UserId { get; set; }
    public User? User { get; set; }

    public string QueryText { get; set; } = string.Empty;
    public string ResponseText { get; set; } = string.Empty;
    
    public string ModelUsed { get; set; } = "ollama"; // ollama, gpt-4, claude-3
    public double CostUsd { get; set; }
    public int PromptTokens { get; set; }
    public int CompletionTokens { get; set; }

    // RAG Metrics
    public bool HasCitations { get; set; }
    public double RetrievalScore { get; set; }
    public double FaithfulnessScore { get; set; }
    
    public DateTime CreatedAt { get; set; } = DateTime.UtcNow;
    public double DurationMs { get; set; }
}
