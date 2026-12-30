import logging
import sys
import httpx
from agent.config import load_settings, mask_secret
from agent.fetcher import fetch_json
from agent.logger import setup_logger

GITHUB_SEARCH_URL = "https://api.github.com/search/repositories"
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

        data = fetch_json(
            url=GITHUB_SEARCH_URL,
            params={
                "q": "ai agent language:python",
                "sort": "stars",
                "order": "desc",
                "per_page": 3,
            },
        )

        repos = data.get("items", [])
        logger.info("Fetched %d repositories from GitHub:", len(repos))
        for repo in repos:
            logger.info(
                "- %s (%d stars) | %s",
                repo["full_name"],
                repo["stargazers_count"],
                repo["html_url"],
            )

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
