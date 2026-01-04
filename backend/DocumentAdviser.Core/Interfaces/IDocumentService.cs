using DocumentAdviser.Core.Entities;

namespace DocumentAdviser.Core.Interfaces;

public interface IDocumentService
{
    Task<Document> UploadDocumentAsync(Guid userId, Stream fileStream, string filename, string contentType);
    Task<IEnumerable<Document>> GetUserDocumentsAsync(Guid userId);
    Task<Document?> GetDocumentAsync(Guid documentId);
    Task DeleteDocumentAsync(Guid documentId);
}
