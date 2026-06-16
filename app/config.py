from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str = "PDF/CSV RAG Chatbot"
    DATABASE_URL: str = "sqlite:///./rag_chatbot.db"
    OPENAI_API_KEY: str
    EMBEDDING_MODEL: str = "text-embedding-3-small"
    CHAT_MODEL: str = "gpt-4.1-mini"
    UPLOAD_DIR: str = "uploads"
    CHROMA_DIR: str = "chroma_db"
    MAX_SEARCH_RESULTS: int = 5

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()