"""
DevOps Intelligence System - Main Entry Point
Supports Web (Streamlit), API (FastAPI), and CLI modes.
"""

import argparse
import sys
from pathlib import Path

# Add project directory to path
project_dir = Path(__file__).parent
sys.path.insert(0, str(project_dir))

from config import settings
from utils.logger import get_logger
from utils.database import initialize_devops_database

logger = get_logger(__name__)


def run_api_server():
    """Run FastAPI server."""
    from api_server import app
    import uvicorn

    logger.info(f"Starting API server on {settings.API_HOST}:{settings.API_PORT}")

    uvicorn.run(
        app,
        host=settings.API_HOST,
        port=settings.API_PORT,
        log_level=settings.LOG_LEVEL.lower()
    )


def run_web_interface():
    """Run Streamlit web interface."""
    import subprocess

    logger.info("Starting Streamlit web interface")

    streamlit_file = project_dir / "web_interface.py"
    subprocess.run([
        "streamlit",
        "run",
        str(streamlit_file),
        "--server.port", str(settings.API_PORT),
        "--server.address", settings.API_HOST
    ])


def run_cli():
    """Run CLI interface."""
    from cli_interface import DevOpsCLI

    logger.info("Starting CLI interface")

    cli = DevOpsCLI()
    cli.run()


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="DevOps Intelligence System - Infrastructure optimization, deployment strategies, and monitoring intelligence"
    )

    parser.add_argument(
        "--mode",
        choices=["api", "web", "cli"],
        default="web",
        help="Run mode: api (FastAPI REST), web (Streamlit UI), or cli (Command Line)"
    )

    parser.add_argument(
        "--init-db",
        action="store_true",
        help="Initialize database with schema and sample data"
    )

    parser.add_argument(
        "--debug",
        action="store_true",
        help="Enable debug mode"
    )

    args = parser.parse_args()

    # Set debug mode
    if args.debug:
        settings.DEBUG = True
        settings.LOG_LEVEL = "DEBUG"

    # Validate configuration
    try:
        settings.validate()
    except ValueError as e:
        logger.error(f"Configuration validation failed: {e}")
        sys.exit(1)

    # Initialize database if requested
    if args.init_db:
        logger.info("Initializing database...")
        try:
            initialize_devops_database()
            logger.info("Database initialized successfully")
        except Exception as e:
            logger.error(f"Database initialization failed: {e}")
            sys.exit(1)

    # Run in selected mode
    try:
        if args.mode == "api":
            run_api_server()
        elif args.mode == "web":
            run_web_interface()
        elif args.mode == "cli":
            run_cli()
    except KeyboardInterrupt:
        logger.info("Shutting down...")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Application error: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
