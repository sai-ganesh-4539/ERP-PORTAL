from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "postgresql://postgres:postgres@localhost:5432/student_db"
    secret_key: str = "change-this-secret-key"
    access_token_expire_minutes: int = 30

    class Config:
        env_file = ".env"


settings = Settings()
