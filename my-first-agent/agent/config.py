import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()


def get_required_env(name: str) -> str:
    value = os.getenv(name, "").strip()
    if not value:
        raise ValueError(f"Required environment variable is missing or empty in .env: {name}")
    return value


@dataclass(frozen=True)
class Settings:
    agent_name: str
    api_key: str
    log_level: str


def load_settings() -> Settings:
    return Settings(
        agent_name=os.getenv("AGENT_NAME", "FirstAgent").strip(),
        api_key=get_required_env("TEST_API_KEY"),
        log_level=os.getenv("LOG_LEVEL", "INFO").upper().strip(),
    )
def mask_secret(value: str) -> str:
    if len(value) >= 8:
        return f"****{value[-4:]}"
    return "****"
