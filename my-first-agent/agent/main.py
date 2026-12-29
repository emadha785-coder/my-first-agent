import logging
import sys
from agent.config import load_settings
from agent.logger import setup_logger


def run() -> None:
    logger = setup_logger()
    try:
        settings = load_settings()
        logger.setLevel(getattr(logging, settings.log_level, logging.INFO))
        logger.info("Starting agent: %s", settings.agent_name)

        masked_key = f"****{settings.api_key[-4:]}"
        logger.info("API key loaded successfully (%s)", masked_key)

        logger.warning("Sample warning: No external API tool connected yet.")
    except ValueError as err:
        logger.error("Configuration error: %s", err)
        sys.exit(1)
    except Exception:
        logger.exception("Unexpected error during execution")
        sys.exit(1)


if __name__ == "__main__":
    run()
