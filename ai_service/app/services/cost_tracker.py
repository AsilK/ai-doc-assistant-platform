class CostTracker:
    def __init__(self):
        # Pricing per 1K tokens (Input, Output)
        self.pricing = {
            "gpt-4o": (0.005, 0.015),
            "claude-3-5-sonnet": (0.003, 0.015),
            "ollama": (0.0, 0.0),
            "none": (0.0, 0.0)
        }

    def calculate_cost(self, model: str, prompt_tokens: int, completion_tokens: int) -> float:
        """
        Calculate total cost in USD.
        """
        rate_in, rate_out = self.pricing.get(model, (0.0, 0.0))
        
        cost_in = (prompt_tokens / 1000) * rate_in
        cost_out = (completion_tokens / 1000) * rate_out
        
        return round(cost_in + cost_out, 6)

    def estimate_tokens(self, text: str) -> int:
        """
        Rough heuristic: 1 token ~= 4 chars or 0.75 words.
        For exact count we'd need tiktoken, but this is sufficient for MVP estimation.
        """
        if not text:
            return 0
        return len(text) // 4
