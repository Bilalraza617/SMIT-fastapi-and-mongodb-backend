from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    PROJECT_NAME: str = "FastAPI Advanced App"
    API_V1_STR: str = "/api/v1"
    
    MONGO_URI: str = "mongodb://localhost:27017"
    DATABASE_NAME: str = "items_advanced_db"
    
    # Load .env variables
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

settings = Settings()
