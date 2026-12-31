import logging
import sys
from pathlib import Path
import httpx
from pydantic import ValidationError
from agent.config import load_settings, mask_secret
from agent.fetcher import fetch_json
from agent.logger import setup_logger
from agent.models import GitHubSearchResponse

GITHUB_SEARCH_URL = "https://api.github.com/search/repositories"
OUTPUT_FILE = Path("output/repos.json")


def run() -> None:
    logger = setup_logger()
    try:
        settings = load_settings()
        logger.setLevel(getattr(logging, settings.log_level, logging.INFO))
        logger.info(
            "Starting agent: %s (key: %s)",
            settings.agent_name,
            mask_secret(settings.api_key),
        )

        raw_data = fetch_json(
            url=GITHUB_SEARCH_URL,
            params={
                "q": "ai agent language:python",
                "sort": "stars",
                "order": "desc",
                "per_page": 3,
            },
        )

        # Validate raw JSON against our contract and strip unused fields
        validated = GitHubSearchResponse.model_validate(raw_data)

        logger.info(
            "Validated %d repositories (out of %d total matches):",
            len(validated.items),
            validated.total_count,
        )
        for repo in validated.items:
            logger.info(
                "- %s (%d stars) | %s",
                repo.full_name,
                repo.stargazers_count,
                repo.html_url,
            )

        # Save clean, filtered JSON to disk
        OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
        OUTPUT_FILE.write_text(validated.model_dump_json(indent=2), encoding="utf-8")
        logger.info("Saved clean JSON output to %s", OUTPUT_FILE)

    except ValidationError as err:
        logger.error("API data failed validation:\n%s", err)
        sys.exit(1)
    except ValueError as err:
        logger.error("Configuration error: %s", err)
        sys.exit(1)
    except httpx.HTTPStatusError as err:
        logger.error(
            "API returned HTTP %d for %s", err.response.status_code, err.request.url
        )
        sys.exit(1)
    except httpx.RequestError as err:
        logger.error("Network failure while contacting API: %s", err)
        sys.exit(1)
    except Exception:
        logger.exception("Unexpected error during execution")
        sys.exit(1)


if __name__ == "__main__":
    run()
