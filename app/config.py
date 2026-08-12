from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    ANTHROPIC_API_KEY: str
    # Cambiar a claude-opus-4-7 para máxima capacidad, o claude-sonnet-4-6 para balance.
    # claude-haiku-4-5 es el más barato: $1/M tokens in, $5/M tokens out.
    MODEL: str = "claude-haiku-4-5"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


settings = Settings()
