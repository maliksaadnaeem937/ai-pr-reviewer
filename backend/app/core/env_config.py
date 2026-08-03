from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    GITHUB_MCP_URL: str = "https://api.githubcopilot.com/mcp/"
    GOOGLE_API_KEY: str
    GITHUB_PAT: str
    MODEL_NAME: str
    OWNER: str
    REPO: str

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
