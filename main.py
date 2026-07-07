"""
main.py
-------
Command-line entry point for the File Organizer project.

Usage:
    python3 main.py /path/to/folder
    python3 main.py /path/to/folder --dry-run
    python3 main.py /path/to/folder --config custom_config.json

Run `python3 main.py --help` for all options.
"""

import argparse
import sys

from organizer import (
    load_config,
    organize_directory,
    print_summary,
    setup_logger,
)


def parse_args():
    parser = argparse.ArgumentParser(
        description="Organize files in a folder into category subfolders "
        "(Images, Documents, Videos, etc.) based on file extension."
    )
    parser.add_argument(
        "directory",
        nargs="?",
        default=".",
        help="Path to the folder you want to organize (default: current folder).",
    )
    parser.add_argument(
        "--config",
        default="config.json",
        help="Path to a JSON config file mapping folder names to extensions "
        "(default: config.json).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview what would happen without moving any files.",
    )
    return parser.parse_args()


def main():
    args = parse_args()
    logger = setup_logger()

    try:
        config = load_config(args.config)
        logger.info(f"Starting organizer on: {args.directory}")
        if args.dry_run:
            logger.info("Running in DRY RUN mode — no files will be moved.")

        summary = organize_directory(
            target_dir=args.directory,
            config=config,
            dry_run=args.dry_run,
            logger=logger,
        )
        print_summary(summary)

    except NotADirectoryError as e:
        logger.error(str(e))
        sys.exit(1)
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
