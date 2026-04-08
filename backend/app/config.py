from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_env: str = "development"
    app_host: str = "0.0.0.0"
    app_port: int = 8000

    db_driver: str = "sqlite"  # "sqlite" for dev, "mysql" for production
    db_host: str = "localhost"
    db_port: int = 3306
    db_name: str = "table_order"
    db_username: str = "root"
    db_password: str = ""
    db_pool_min: int = 5
    db_pool_max: int = 20

    jwt_secret_key: str = ""
    jwt_algorithm: str = "HS256"
    jwt_expire_seconds: int = 57600  # 16 hours

    s3_bucket_name: str = "table-order-images"
    s3_region: str = "ap-northeast-2"

    secrets_db_credentials: str = "table-order/db-credentials"
    secrets_jwt_secret: str = "table-order/jwt-secret"

    cors_origins: str = "http://localhost:3000"

    log_level: str = "INFO"

    @property
    def is_production(self) -> bool:
        return self.app_env == "production"

    @property
    def cors_origins_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",")]

    @property
    def database_url(self) -> str:
        if self.db_driver == "sqlite":
            return f"sqlite+aiosqlite:///./{self.db_name}.db"
        return (
            f"mysql+aiomysql://{self.db_username}:{self.db_password}"
            f"@{self.db_host}:{self.db_port}/{self.db_name}"
            f"?charset=utf8mb4"
        )

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()
