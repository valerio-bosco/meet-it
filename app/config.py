from enum import Enum

from pydantic_settings import BaseSettings


class TranscriptionProviderType(str, Enum):
    OPENAI_WHISPER = "openai_whisper"
    LOCAL_WHISPER = "local_whisper"
    ASSEMBLYAI = "assemblyai"


class LLMProviderType(str, Enum):
    CLAUDE = "claude"
    OPENAI = "openai"
    OLLAMA = "ollama"
    GROQ = "groq"


class StorageBackendType(str, Enum):
    LOCAL = "local"
    S3 = "s3"


class Settings(BaseSettings):
    APP_NAME: str = "Meeting Intelligence Platform"
    DEBUG: bool = False

    # Database
    DATABASE_URL: str = "postgresql+asyncpg://meetings:meetings@localhost:5432/meetings_db"

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"

    # JWT
    SECRET_KEY: str = "change-me-to-a-real-secret-key"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # Providers
    TRANSCRIPTION_PROVIDER: TranscriptionProviderType = TranscriptionProviderType.OPENAI_WHISPER
    TRANSCRIPTION_LANGUAGE: str = ""  # ISO-639-1 code (e.g. "it", "en", "es"). Empty = auto-detect.
    LLM_PROVIDER: LLMProviderType = LLMProviderType.CLAUDE
    STORAGE_BACKEND: StorageBackendType = StorageBackendType.LOCAL

    # API Keys
    OPENAI_API_KEY: str = ""
    ANTHROPIC_API_KEY: str = ""
    ASSEMBLYAI_API_KEY: str = ""

    # Local Storage
    LOCAL_STORAGE_PATH: str = "./storage"

    # S3 Storage
    S3_BUCKET: str = ""
    S3_REGION: str = "us-east-1"
    S3_ENDPOINT_URL: str = ""
    AWS_ACCESS_KEY_ID: str = ""
    AWS_SECRET_ACCESS_KEY: str = ""

    # Ollama (free, local)
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "llama3"

    # Groq (free, fast cloud inference)
    GROQ_API_KEY: str = ""
    GROQ_MODEL: str = "llama-3.3-70b-versatile"

    # Upload
    MAX_UPLOAD_SIZE_MB: int = 500

    @property
    def sync_database_url(self) -> str:
        return self.DATABASE_URL.replace("+asyncpg", "+psycopg2")

    model_config = {"env_file": ".env", "case_sensitive": True}


settings = Settings()
