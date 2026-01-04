from fastapi import APIRouter, HTTPException, BackgroundTasks
from app.models.schemas import QueryRequest, QueryResponse, Source
from app.services.embedder import Embedder
from app.services.retriever import Retriever
from app.services.generator import Generator

from app.services.guardrails import Guardrails

router = APIRouter(prefix="/query", tags=["query"])

embedder = Embedder()
retriever = Retriever()
generator = Generator()
guardrails = Guardrails()

@router.post("/", response_model=QueryResponse)
async def query_documents(request: QueryRequest):
    # 0. Input Guardrails (Filter)
    is_safe, refusal_reason = guardrails.validate_input(request.query)
    if not is_safe:
        return QueryResponse(
            answer=refusal_reason,
            sources=[],
            model_used="none",
            latency_ms=0,
            cost_usd=0,
            retrieval_score=0
        )

    # 1. Embed query (using local model for speed)
    query_vector = embedder.get_embedding(request.query)

    # 2. Retrieve relevant chunks
    results = retriever.search(
        query_vector=query_vector,
        limit=3,
        document_ids=request.document_ids
    )

    # 3. Format context
    context_chunks = []
    sources = []
    
    for hit in results:
        payload = hit.payload
        context_chunks.append({
            "text": payload.get("text"),
            "source_id": payload.get("document_id"),
            "score": hit.score
        })
        sources.append(Source(
            text=payload.get("text")[:100] + "...", 
            score=hit.score,
            document_id=payload.get("document_id")
        ))
    
    # 3.5 Calculate Trust Score & Check Fallback
    trust_score = guardrails.calculate_trust_score(context_chunks, request.query)
    
    if guardrails.should_refuse_answer(trust_score):
        return QueryResponse(
            answer=guardrails.get_canned_refusal(request.language),
            sources=sources, # We still show what we found, to explain WHY we failed
            model_used="none",
            latency_ms=0,
            cost_usd=0,
            retrieval_score=trust_score
        )

    # 4. Generate answer (Sandwich Defense)
    context_text = "\n\n".join([f"[Source {i+1}]: {chunk['text']}" for i, chunk in enumerate(context_chunks)])
    prompt = guardrails.construct_sandwich_prompt(request.query, context_text, request.language)
    
    answer = generator.generate(prompt, model=request.model)

    # 5. Measure & Track
    from app.services.cost_tracker import CostTracker
    tracker = CostTracker()
    
    # Estimate tokens (MVP)
    prompt_tokens = tracker.estimate_tokens(prompt)
    completion_tokens = tracker.estimate_tokens(answer)
    cost = tracker.calculate_cost(request.model, prompt_tokens, completion_tokens)

    return QueryResponse(
        answer=answer,
        sources=sources,
        model_used=request.model,
        latency_ms=0, # TODO: Track time
        cost_usd=cost,
        retrieval_score=trust_score
    )
