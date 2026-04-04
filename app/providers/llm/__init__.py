from app.config import settings
from app.providers.llm.base import LLMProvider
from app.providers.registry import registry

registry.register(LLMProvider, "claude", "app.providers.llm.claude", "ClaudeLLMProvider")
registry.register(LLMProvider, "openai", "app.providers.llm.openai_llm", "OpenAILLMProvider")
registry.register(LLMProvider, "ollama", "app.providers.llm.ollama", "OllamaLLMProvider")
registry.register(LLMProvider, "groq", "app.providers.llm.groq", "GroqLLMProvider")


def get_llm_provider() -> LLMProvider:
    return registry.resolve(LLMProvider, settings.LLM_PROVIDER.value)
