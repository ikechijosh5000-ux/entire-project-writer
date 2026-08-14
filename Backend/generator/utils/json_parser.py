"""
generator/utils/json_parser.py

Structured output parser for LLM responses.

Responsibilities
----------------
- Parse raw JSON
- Extract JSON from markdown code fences
- Extract JSON from <json> tags
- Extract the first valid JSON object or array
- Validate parsed data type
- Raise meaningful exceptions

All LLM-generated structured outputs should pass through this module.
"""

from __future__ import annotations

import json
import re
from typing import Any

from generator.exceptions import JSONParseError


JSON_BLOCK_PATTERN = re.compile(
    r"```(?:json)?\s*(.*?)```",
    re.DOTALL | re.IGNORECASE,
)

JSON_TAG_PATTERN = re.compile(
    r"<json>(.*?)</json>",
    re.DOTALL | re.IGNORECASE,
)


def parse_json(text: str) -> Any:
    """
    Parse a JSON string.

    Raises
    ------
    JSONParseError
    """

    try:
        return json.loads(text)

    except json.JSONDecodeError as exc:
        raise JSONParseError(str(exc)) from exc


def extract_markdown_json(text: str) -> str | None:
    """
    Extract JSON from a markdown code block.

    Returns
    -------
    JSON string or None.
    """

    match = JSON_BLOCK_PATTERN.search(text)

    if match:
        return match.group(1).strip()

    return None


def extract_tagged_json(text: str) -> str | None:
    """
    Extract JSON wrapped in <json> tags.
    """

    match = JSON_TAG_PATTERN.search(text)

    if match:
        return match.group(1).strip()

    return None


def extract_first_json(text: str) -> str:
    """
    Extract the first JSON object or array from arbitrary text.

    Supports nested braces.
    """

    start = None
    stack = []

    for index, char in enumerate(text):
        if char in "{[":
            if start is None:
                start = index
            stack.append(char)

        elif char in "}]":
            if not stack:
                continue

            opening = stack.pop()

            if (opening == "{" and char != "}") or (opening == "[" and char != "]"):
                continue

            if not stack and start is not None:
                return text[start : index + 1]

    raise JSONParseError("No JSON object or array could be extracted.")


def parse_llm_json(text: str) -> Any:
    """
    Parse JSON from an arbitrary LLM response.

    Strategy
    --------
    1. Direct JSON
    2. Markdown code block
    3. <json> tags
    4. Embedded JSON extraction
    """

    text = text.strip()

    # -----------------------------------------------------
    # Direct JSON
    # -----------------------------------------------------

    try:
        return parse_json(text)

    except JSONParseError:
        pass

    # -----------------------------------------------------
    # Markdown
    # -----------------------------------------------------

    markdown = extract_markdown_json(text)

    if markdown:
        try:
            return parse_json(markdown)

        except JSONParseError:
            pass

    # -----------------------------------------------------
    # <json>
    # -----------------------------------------------------

    tagged = extract_tagged_json(text)

    if tagged:
        try:
            return parse_json(tagged)

        except JSONParseError:
            pass

    # -----------------------------------------------------
    # Embedded JSON
    # -----------------------------------------------------

    embedded = extract_first_json(text)

    return parse_json(embedded)


def expect_object(data: Any) -> dict[str, Any]:
    """
    Ensure parsed JSON is an object.
    """

    if not isinstance(data, dict):
        raise JSONParseError("Expected JSON object.")

    return data


def expect_array(data: Any) -> list[Any]:
    """
    Ensure parsed JSON is an array.
    """

    if not isinstance(data, list):
        raise JSONParseError("Expected JSON array.")

    return data
