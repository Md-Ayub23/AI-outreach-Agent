# ai/llm.py

from .groq_llm import GroqLLM
from .ollama_llm import OllamaLLM

class LLMRouter:
    def __init__(self, groq_key, ollama_path):
        self.groq = GroqLLM(api_key=groq_key)
        self.ollama = OllamaLLM(model_path=ollama_path)

    def generate_message(self, prompt: str, mode: str = "fast"):
        """
        mode = "fast" -> Groq
        mode = "private" -> Ollama
        """
        if mode == "fast":
            return self.groq.generate(prompt)
        elif mode == "private":
            return self.ollama.generate(prompt)
        else:
            raise ValueError("Unknown LLM mode")
