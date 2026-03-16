from app.config import LLMProviderType, settings
from app.providers.llm.base import LLMProvider


def get_llm_provider() -> LLMProvider:
    match settings.LLM_PROVIDER:
        case LLMProviderType.CLAUDE:
            from app.providers.llm.claude import ClaudeLLMProvider

            return ClaudeLLMProvider(api_key=settings.ANTHROPIC_API_KEY)
        case LLMProviderType.OPENAI:
            from app.providers.llm.openai_llm import OpenAILLMProvider

            return OpenAILLMProvider(api_key=settings.OPENAI_API_KEY)
        case LLMProviderType.OLLAMA:
            from app.providers.llm.ollama import OllamaLLMProvider

            return OllamaLLMProvider(
                base_url=settings.OLLAMA_BASE_URL, model=settings.OLLAMA_MODEL
            )
        case LLMProviderType.GROQ:
            from app.providers.llm.groq import GroqLLMProvider

            return GroqLLMProvider(
                api_key=settings.GROQ_API_KEY, model=settings.GROQ_MODEL
            )
        case _:
            raise ValueError(f"Unknown LLM provider: {settings.LLM_PROVIDER}")
