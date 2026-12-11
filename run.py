#!/usr/bin/env python3
"""
WeKnora Python backend entry point.
Equivalent to cmd/server/main.go.
"""
import os
import sys

from app.config.settings import get_settings
from app.factory import create_app
from app.utils.logger import configure_logging, get_logger


def main():
    settings = get_settings()
    configure_logging(settings.log_level)
    log = get_logger("main")

    log.info("Starting WeKnora Python backend v0.9.1")
    log.info(f"Database: {settings.database.driver}")
    log.info(f"Vector store: {settings.vector_store.type}")
    log.info(f"Storage: {settings.storage.type}")

    app = create_app()

    # In production use gunicorn; this is for dev/debug
    debug = settings.server.gin_mode != "release"
    app.run(
        host=settings.server.host,
        port=settings.server.port,
        debug=debug,
    )


if __name__ == "__main__":
    main()
