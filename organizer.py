"""
organizer.py
------------
Core logic for the File Organizer project.

This module contains all the reusable functions that scan a target
directory and move files into category folders (Images, Documents,
Videos, etc.) based on their file extension.

Keeping this logic separate from main.py makes it easy to:
- unit test independently
- reuse in other scripts
- extend with new features (e.g. GUI, scheduler) later
"""

import json
import shutil
import logging
from pathlib import Path
from datetime import datetime


def load_config(config_path: str = "config.json") -> dict:
    """
    Load the extension -> folder-name mapping from a JSON config file.

    If the config file does not exist, a sensible default mapping is
    returned instead, so the tool still works out of the box.
    """
    config_file = Path(config_path)

    if config_file.exists():
        with open(config_file, "r") as f:
            return json.load(f)

    # Fallback default mapping
    return {
        "Images": [".jpg", ".jpeg", ".png", ".gif", ".svg", ".webp", ".bmp", ".heic"],
        "Documents": [".pdf", ".doc", ".docx", ".txt", ".xlsx", ".ppt", ".pptx", ".csv"],
        "Videos": [".mp4", ".mov", ".avi", ".mkv", ".wmv"],
        "Audio": [".mp3", ".wav", ".aac", ".flac", ".m4a"],
        "Archives": [".zip", ".rar", ".7z", ".tar", ".gz"],
        "Code": [".py", ".js", ".html", ".css", ".java", ".cpp", ".c", ".json"],
        "Installers": [".exe", ".dmg", ".pkg", ".msi"],
    }


def build_extension_lookup(config: dict) -> dict:
    """
    Convert {"Images": [".jpg", ".png"], ...} into a flat lookup:
    {".jpg": "Images", ".png": "Images", ...}
    This makes matching a file's extension to its folder O(1).
    """
    lookup = {}
    for folder_name, extensions in config.items():
        for ext in extensions:
            lookup[ext.lower()] = folder_name
    return lookup


def setup_logger(log_file: str = "organizer.log") -> logging.Logger:
    """Configure a logger that writes to both console and a log file."""
    logger = logging.getLogger("file_organizer")
    logger.setLevel(logging.INFO)
    logger.handlers.clear()

    formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")

    file_handler = logging.FileHandler(log_file)
    file_handler.setFormatter(formatter)

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    return logger


def get_unique_destination(destination_folder: Path, filename: str) -> Path:
    """
    Avoid overwriting existing files. If 'report.pdf' already exists in the
    destination, this returns 'report (1).pdf', 'report (2).pdf', etc.
    """
    destination = destination_folder / filename
    if not destination.exists():
        return destination

    stem = destination.stem
    suffix = destination.suffix
    counter = 1
    while destination.exists():
        destination = destination_folder / f"{stem} ({counter}){suffix}"
        counter += 1
    return destination


def organize_directory(
    target_dir: str,
    config: dict = None,
    dry_run: bool = False,
    logger: logging.Logger = None,
) -> dict:
    """
    Scan target_dir (non-recursively) and move every file into a
    subfolder named after its category (Images, Documents, etc).

    Args:
        target_dir: path to the folder you want organized.
        config: extension->folder mapping (loads default config if None).
        dry_run: if True, only prints/logs what WOULD happen, moves nothing.
        logger: optional logger; a default one is created if not provided.

    Returns:
        A summary dict: {"Images": 3, "Documents": 5, "Other": 1, ...}
    """
    if logger is None:
        logger = setup_logger()

    if config is None:
        config = load_config()

    extension_lookup = build_extension_lookup(config)
    target_path = Path(target_dir).expanduser().resolve()

    if not target_path.is_dir():
        raise NotADirectoryError(f"'{target_path}' is not a valid directory.")

    summary = {}

    # Only look at files directly inside target_dir (skip subfolders,
    # including any category folders we ourselves created earlier).
    for item in sorted(target_path.iterdir()):
        if item.is_dir():
            continue
        # Don't try to move our own log file or config file
        if item.name in ("organizer.log", "config.json"):
            continue

        extension = item.suffix.lower()
        folder_name = extension_lookup.get(extension, "Other")

        destination_folder = target_path / folder_name
        destination_path = get_unique_destination(destination_folder, item.name)

        if dry_run:
            logger.info(f"[DRY RUN] Would move '{item.name}' -> '{folder_name}/'")
        else:
            destination_folder.mkdir(exist_ok=True)
            shutil.move(str(item), str(destination_path))
            logger.info(f"Moved '{item.name}' -> '{folder_name}/'")

        summary[folder_name] = summary.get(folder_name, 0) + 1

    return summary


def print_summary(summary: dict) -> None:
    """Pretty-print the results of an organize_directory() run."""
    if not summary:
        print("\nNo files found to organize.")
        return

    print("\nSummary:")
    print("-" * 30)
    total = 0
    for folder, count in sorted(summary.items()):
        print(f"  {folder:<15} {count} file(s)")
        total += count
    print("-" * 30)
    print(f"  {'Total':<15} {total} file(s)")
    print(f"\nCompleted at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
