using DocumentAdviser.Core.Entities;

namespace DocumentAdviser.Core.Interfaces;

public interface IAiServiceClient
{
    Task<bool> ProcessDocumentAsync(Document document);
    Task<string> QueryAsync(string query, Guid[] documentIds, string model = "ollama", string language = "en");
}
