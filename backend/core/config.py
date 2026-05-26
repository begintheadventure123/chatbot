from functools import lru_cache
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Typed runtime configuration.

    Runtime config is intentionally centralized. Domain packages and adapters
    should receive these settings through dependency construction, not read
    environment variables directly.
    """

    model_config = SettingsConfigDict(env_file=".env", extra="ignore", case_sensitive=False)

    app_name: str = "standard-chatbot"
    environment: str = "local"
    log_level: str = "INFO"
    api_prefix: str = "/api/v1"
    build_version: str = "local"

    llm_provider: Literal["openai", "azure_openai", "stub"] = "stub"
    llm_model: str = "gpt-4o-mini"
    openai_api_key: str | None = None
    embedding_model: str = "text-embedding-3-small"

    postgres_host: str | None = Field(default=None, alias="DB_HOST")
    postgres_port: int = Field(default=5432, alias="DB_PORT")
    postgres_db: str | None = Field(default=None, alias="DB_NAME")
    postgres_user: str | None = Field(default=None, alias="DB_USER")
    postgres_password: str | None = Field(default=None, alias="DB_PASSWORD")
    postgres_sslmode: str | None = Field(default=None, alias="DB_SSLMODE")
    dashboard_table: str = "chatbot_incident_reports_dashboard"

    qdrant_url: str | None = Field(default=None, alias="QCLIENT_URL")
    qdrant_port: int = Field(default=6333, alias="QCLIENT_PORT")
    qdrant_api_key: str | None = Field(default=None, alias="QCLIENT_API_KEY")
    semantic_collection: str = Field(default="salw_incidents_semantic", alias="SALW_SEMANTIC_COLLECTION")

    redis_host: str | None = Field(default=None, alias="Redis_Host")
    redis_port: int = Field(default=6379, alias="Redis_Port")
    redis_db: int = Field(default=0, alias="Redis_DB")
    redis_password: str | None = Field(default=None, alias="Redis_Password")

    arcgis_token_url: str | None = Field(default=None, alias="OAuthTokenURL")
    arcgis_client_id: str | None = Field(default=None, alias="OAuthClientId")
    arcgis_client_secret: str | None = Field(default=None, alias="OAuthClientSecret")
    arcgis_feature_url: str | None = Field(default=None, alias="FeatureURL")

    langchain_tracing_v2: bool = Field(default=False, alias="LANGCHAIN_TRACING_V2")
    langchain_endpoint: str | None = Field(default=None, alias="LANGCHAIN_ENDPOINT")
    langchain_api_key: str | None = Field(default=None, alias="LANGCHAIN_API_KEY")
    langchain_project: str | None = Field(default=None, alias="LANGCHAIN_PROJECT")

    public_rate_limit_per_minute: int = 10
    public_rate_limit_per_hour: int = 60
    auth_rate_limit_per_minute: int = 20
    auth_rate_limit_per_hour: int = 120
    request_max_chars: int = 8000


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
