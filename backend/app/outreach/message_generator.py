# outreach/message_generator.py

from ai.llm import LLMRouter

# Initialize once with API keys / paths
llm_router = LLMRouter(groq_key="YOUR_GROQ_KEY", ollama_path="llama-3.1-8b-instant")

def create_outreach_message(lead: dict, product: dict, channel: str = "email"):
    """
    Generates a personalized message per lead and channel
    """
    prompt = f"""
    You are a senior sales rep.
    Product: {product['name']}
    Target: {lead['role']} at {lead['company']}
    Lead pain points: {', '.join(lead['pain_points'])}
    
    Write a personalized, concise, polite outreach message suitable for {channel}.
    """

    # Decide LLM mode: fast for exploration, private for deal stage
    mode = "fast" if lead.get("stage") == "lead" else "private"
    message = llm_router.generate_message(prompt, mode=mode)
    return message
