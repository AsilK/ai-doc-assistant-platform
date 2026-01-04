using DocumentAdviser.Core.Entities;
using DocumentAdviser.Core.Interfaces;
using System.Net.Http.Json;
using System.Text.Json;

namespace DocumentAdviser.Api.Services;

public class AiServiceClient : IAiServiceClient
{
    private readonly HttpClient _httpClient;
    private readonly IConfiguration _configuration;

    public AiServiceClient(HttpClient httpClient, IConfiguration configuration)
    {
        _httpClient = httpClient;
        _configuration = configuration;
        var baseUrl = _configuration["AiService:BaseUrl"] ?? "http://ai_service:8001";
        _httpClient.BaseAddress = new Uri(baseUrl);
    }

    public async Task<bool> ProcessDocumentAsync(Document document)
    {
        // For local development where file is on disk
        // We might simply pass the path if sharing volumes, or upload file content.
        // Assuming shared volume for now as configured in docker-compose ("uploads")
        
        var content = new FormUrlEncodedContent(new[]
        {
            new KeyValuePair<string, string>("file_path", document.FilePath),
            new KeyValuePair<string, string>("document_id", document.Id.ToString())
        });

        var response = await _httpClient.PostAsync("/documents/process", content);
        return response.IsSuccessStatusCode;
    }

    public record QueryRequest(string query, Guid[] document_ids, string model, string language);
    public record Source(string text, double score, string document_id, int? page_number);
    public record QueryResponse(string answer, Source[] sources, string model_used, double latency_ms, double cost_usd, double retrieval_score);

    public async Task<string> QueryAsync(string query, Guid[] documentIds, string model = "ollama", string language = "en")
    {
        var request = new QueryRequest(query, documentIds, model, language);
        var response = await _httpClient.PostAsJsonAsync("/query/", request);
        
        if (!response.IsSuccessStatusCode)
            return "Error communicating with AI service.";

        var result = await response.Content.ReadFromJsonAsync<QueryResponse>();
        
        // Formatted result for MVP (in valid JSON or just text depending on requirement)
        // Here we return the raw answer, but the caller might want metadata.
        // For "citations", we append them.
        
        var sb = new System.Text.StringBuilder();
        sb.AppendLine(result.answer);
        sb.AppendLine();
        sb.AppendLine("Sources:");
        foreach (var source in result.sources)
        {
             sb.AppendLine($"- {source.text} (Score: {source.score:F2})");
        }
        
        return sb.ToString();
    }
}
