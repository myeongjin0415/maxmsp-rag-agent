"""
Configuration management for MaxMSP RAG Agent
"""
from pydantic_settings import BaseSettings
from pydantic import Field
from pathlib import Path
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # OpenAI
    openai_api_key: str = Field(..., env="OPENAI_API_KEY")
    embedding_model: str = Field(default="text-embedding-3-small")
    llm_model: str = Field(default="gpt-4o-mini")
    
    # Vector Database
    chroma_persist_dir: str = Field(default="./data/vectordb")
    collection_name: str = Field(default="maxmsp_docs")
    
    # Crawler
    crawl_delay: float = Field(default=1.0)
    max_pages: int = Field(default=500)
    
    # Paths
    @property
    def project_root(self) -> Path:
        return Path(__file__).parent.parent
    
    @property
    def data_dir(self) -> Path:
        return self.project_root / "data"
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"


@lru_cache()
def get_settings() -> Settings:
    return Settings()