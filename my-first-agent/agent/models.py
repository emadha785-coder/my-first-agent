from datetime import datetime
from pydantic import BaseModel, Field, HttpUrl


class Repository(BaseModel):
    # Required fields: must exist and follow these rules
    full_name: str = Field(min_length=1)
    stargazers_count: int = Field(ge=0)  # Must be 0 or higher
    html_url: HttpUrl                    # Must be a valid http/https URL
    updated_at: datetime

    # Optional fields: GitHub often returns null for these
    description: str | None = None
    language: str | None = None


class GitHubSearchResponse(BaseModel):
    total_count: int = Field(ge=0)
    items: list[Repository]
