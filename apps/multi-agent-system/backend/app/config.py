from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "multi-agent-workflow"
    host: str = "0.0.0.0"
    port: int = 8001
    database_url: str = "sqlite:///./workflow.db"
    llm_provider: str = "mock"
    openai_api_key: str = ""
    anthropic_api_key: str = ""
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
