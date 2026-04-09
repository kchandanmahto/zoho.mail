from dotenv import load_dotenv
from pydantic_settings import BaseSettings

load_dotenv()


class Settings(BaseSettings):
    """Application configuration loaded from environment variables."""

    GROQ_API_KEY: str
    GROQ_API_URL: str = "https://api.groq.ai"
    MODEL_NAME: str = "llama3"
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    class Config:
        env_file = ".env"


settings = Settings()
