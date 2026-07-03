from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    db_host: str = "postgres"
    db_port: int = 5432
    db_user: str = "postgres"
    db_password: str = "postgres"
    db_name: str = "search_service"

    es_host: str = "elasticsearch"
    es_port: int = 9200

    csv_path: str = "/app/posts.csv"

    @property
    def database_url(self) -> str:
        return (
            f"postgresql+asyncpg://{self.db_user}:{self.db_password}"
            f"@{self.db_host}:{self.db_port}/{self.db_name}"
        )

    @property
    def elasticsearch_url(self) -> str:
        return f"http://{self.es_host}:{self.es_port}"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()