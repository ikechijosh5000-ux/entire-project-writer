"""
generator/utils/files.py

Filesystem utilities for the AI Backend Project Generator.

Responsibilities
----------------
- Create directories
- Read files
- Write files
- Delete files/directories
- Copy files
- Move files
- JSON helpers
- Path validation

All filesystem access throughout the application should use this module.
"""

from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import Any

from generator.core.logger import get_logger
from generator.exceptions import (
    DirectoryCreationError,
    FileReadError,
    FileSystemError,
    FileWriteError,
)

logger = get_logger(__name__)


def ensure_directory(path: Path) -> Path:
    """
    Create a directory if it does not already exist.

    Args:
        path: Directory path.

    Returns:
        Path: The created/existing directory.
    """
    try:
        path.mkdir(parents=True, exist_ok=True)
        return path

    except Exception as exc:
        raise DirectoryCreationError(str(exc)) from exc


def read_text(path: Path, encoding: str = "utf-8") -> str:
    """
    Read a UTF-8 text file.
    """
    try:
        return path.read_text(encoding=encoding)

    except Exception as exc:
        raise FileReadError(str(exc)) from exc


def write_text(
    path: Path,
    content: str,
    encoding: str = "utf-8",
) -> None:
    """
    Write text to a file.

    Parent directories are automatically created.
    """

    try:
        ensure_directory(path.parent)
        path.write_text(content, encoding=encoding)

    except Exception as exc:
        raise FileWriteError(str(exc)) from exc


def read_json(path: Path) -> dict[str, Any]:
    """
    Read a JSON file.
    """

    try:
        return json.loads(read_text(path))

    except Exception as exc:
        raise FileReadError(str(exc)) from exc


def write_json(
    path: Path,
    data: dict[str, Any],
    indent: int = 4,
) -> None:
    """
    Write JSON to disk.
    """

    try:
        ensure_directory(path.parent)

        path.write_text(
            json.dumps(
                data,
                indent=indent,
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )

    except Exception as exc:
        raise FileWriteError(str(exc)) from exc


def copy_file(source: Path, destination: Path) -> None:
    """
    Copy a file.
    """

    try:
        ensure_directory(destination.parent)
        shutil.copy2(source, destination)

    except Exception as exc:
        raise FileSystemError(str(exc)) from exc


def move_file(source: Path, destination: Path) -> None:
    """
    Move a file.
    """

    try:
        ensure_directory(destination.parent)
        shutil.move(str(source), str(destination))

    except Exception as exc:
        raise FileSystemError(str(exc)) from exc


def delete_file(path: Path) -> None:
    """
    Delete a file if it exists.
    """

    try:
        if path.exists():
            path.unlink()

    except Exception as exc:
        raise FileSystemError(str(exc)) from exc


def delete_directory(path: Path) -> None:
    """
    Delete an entire directory tree.
    """

    try:
        if path.exists():
            shutil.rmtree(path)

    except Exception as exc:
        raise FileSystemError(str(exc)) from exc


def file_exists(path: Path) -> bool:
    """
    Check whether a file exists.
    """
    return path.is_file()


def directory_exists(path: Path) -> bool:
    """
    Check whether a directory exists.
    """
    return path.is_dir()


def list_files(
    directory: Path,
    pattern: str = "*",
) -> list[Path]:
    """
    Return matching files within a directory.
    """

    if not directory.exists():
        return []

    return sorted(file for file in directory.rglob(pattern) if file.is_file())
