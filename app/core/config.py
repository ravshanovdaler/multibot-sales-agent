from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    DATABASE_URL: str
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440
    POSTGRES_PASSWORD: str = "changeme"
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "mistral"
    OLLAMA_EMBEDDING_MODEL: str = "nomic-embed-text"
    OLLAMA_API_KEY: str = ""
    UPLOAD_DIR: str = "uploads"

    model_config = SettingsConfigDict(env_file=".env")

settings = Settings()
