"""
main.py

Entry point for the AI Backend Project Generator.

Responsibilities
----------------
- Parse command-line arguments
- Initialize the application
- Create the generation request
- Execute the generation pipeline
- Handle top-level exceptions

Business logic belongs in the ProjectGenerator service, not here.
"""

from __future__ import annotations

import argparse
import sys

from generator.config import bootstrap
from generator.core.logger import get_logger
from generator.generator import ProjectGenerator

logger = get_logger(__name__)


def build_parser() -> argparse.ArgumentParser:
    """
    Create the command-line interface.
    """

    parser = argparse.ArgumentParser(
        prog="backend-generator",
        description="AI Backend Project Generator",
    )

    parser.add_argument(
        "description",
        help="Project description.",
    )

    parser.add_argument(
        "--output",
        help="Output directory.",
        default=None,
    )

    parser.add_argument(
        "--provider",
        help="LLM provider.",
        default=None,
    )

    parser.add_argument(
        "--model",
        help="LLM model override.",
        default=None,
    )

    parser.add_argument(
        "--debug",
        action="store_true",
        help="Enable debug logging.",
    )

    return parser


def main() -> int:
    """
    Application entry point.

    Returns
    -------
    Exit code.
    """

    parser = build_parser()

    args = parser.parse_args()

    try:
        context = bootstrap()

        generator = ProjectGenerator(
            context=context,
        )

        project = generator.generate(
            description=args.description,
            output_directory=args.output,
            provider=args.provider,
            model=args.model,
        )

        logger.info(
            "Project generated successfully: %s",
            project.root_directory,
        )

        return 0

    except KeyboardInterrupt:
        logger.warning("Generation cancelled by user.")

        return 130

    except Exception:
        logger.exception("Project generation failed.")

        return 1


if __name__ == "__main__":
    sys.exit(main())
