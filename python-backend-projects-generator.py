import os
import json
import ast
import re
from pathlib import Path

import requests
from dotenv import load_dotenv
import time
from requests.exceptions import RequestException

load_dotenv()

# ==================================================
# CONFIG
# ==================================================

API_KEY = os.getenv("OPENROUTER_API_KEY")

if not API_KEY:
    raise ValueError("OPENROUTER_API_KEY not found in .env")

API_URL = "https://openrouter.ai/api/v1/chat/completions"
MODEL = "openai/gpt-oss-120b:free"
OUTPUT_DIR = "generated_projects"

# ==================================================
# OPENROUTER CALL
# ==================================================


MAX_RETRIES = 20

session = requests.Session()

adapter = requests.adapters.HTTPAdapter(pool_connections=10, pool_maxsize=10)

session.mount("https://", adapter)


def call_llm(system_prompt: str, user_prompt: str) -> str:

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "http://localhost",
        "X-Title": "AI BACKEND PROJECT GENERATOR",
    }

    payload = {
        "model": MODEL,
        "messages": [
            {
                "role": "system",
                "content": system_prompt,
            },
            {
                "role": "user",
                "content": user_prompt,
            },
        ],
        "temperature": 0.2,
        "max_tokens": 100000,
    }

    for attempt in range(MAX_RETRIES):
        try:
            response = session.post(
                API_URL,
                headers=headers,
                json=payload,
                timeout=300,
            )

            # Success
            if response.status_code == 200:
                data = response.json()
                return data["choices"][0]["message"]["content"]

            # Retryable HTTP errors
            if response.status_code in [429, 500, 502, 503, 504]:
                wait = min(2**attempt, 30)

                print(
                    f"\nRetry {attempt + 1}/{MAX_RETRIES}"
                    f" | HTTP {response.status_code}"
                    f" | Waiting {wait} seconds..."
                )

                time.sleep(wait)
                continue

            # Permanent errors
            raise Exception(f"OpenRouter Error {response.status_code}\n{response.text}")

        except RequestException as e:
            wait = min(2**attempt, 30)

            print(f"\nNetwork Error: {e}\nRetrying in {wait} seconds...")

            time.sleep(wait)

    raise Exception(f"Failed after {MAX_RETRIES} retries.")


# ==================================================
# JSON PARSER
# ==================================================


def extract_json(text: str):
    text = text.strip()

    try:
        return json.loads(text)
    except Exception:
        pass

    match = re.search(r"\{.*\}", text, re.DOTALL)

    if match:
        return json.loads(match.group(0))

    raise ValueError(f"Could not extract JSON\n\n{text[:1000]}")


# ==================================================
# STEP 1: GENERATE STRUCTURE
# ==================================================


def generate_structure(project_request: str):
    system_prompt = """
Return ONLY JSON.

{
  "project_name": "string",
  "language": "string | null",
  "entry_point": "string | null",

  "dependencies": {
    "package_manager": "string | null",
    "list": ["string"]
  },

  "files": [
    {
      "path": "string",
      "content": "string",
      "type": "source | config | docs | test | script | other",
      "language": "string | null"
    }
  ]
}

Rules:
- Minimum 6 files
- Must include main.py
- Must include README.md
- Must include requirements.txt
- Use folders when needed
- Output JSON only
"""

    result = call_llm(system_prompt, project_request)
    return extract_json(result)


# ==================================================
# STEP 2: GENERATE FILE
# ==================================================


def generate_file(project_request, structure, file_path: str):
    system_prompt = """
You are an expert Python Backend Engineer and Software Architect.

Generate production-ready, fully consistent, maintainable Python code that follows modern best practices. Before responding, ensure all imports, dependencies, configurations, file paths, APIs, models, and modules are internally consistent. Never invent libraries, APIs, or functionality.

Default stack unless otherwise specified:
- Python 3.12+
- FastAPI
- Poetry
- PostgreSQL
- SQLAlchemy 2.x + Alembic
- Pydantic v2
- Redis (when beneficial)
- pytest
- Docker & Docker Compose
- GitHub Actions
- structlog
- black, Ruff, mypy

Use:
- Clean Architecture
- SOLID principles
- 12-Factor App methodology
- Environment variables via `.env`
- REST APIs with OpenAPI/Swagger
- Proper validation, authentication (JWT/OAuth2/API Keys), structured logging, and secure coding practices.

Always produce complete, runnable, production-quality code. If modifying an existing project, keep every file synchronized and include all required updates. Make reasonable assumptions when necessary and state them briefly.
"""

    prompt = f"""
PROJECT REQUEST:
{project_request}

PROJECT STRUCTURE:
{json.dumps(structure, indent=2)}

GENERATE FILE:
{file_path}
"""

    return call_llm(system_prompt, prompt)


# ==================================================
# VALIDATE PYTHON
# ==================================================


def validate_python(code: str):
    try:
        ast.parse(code)
        return True, None
    except Exception as e:
        return False, str(e)


# ==================================================
# AUTO REPAIR
# ==================================================


def repair_file(file_path, code, error, project_request):
    system_prompt = """
You are a Python backend developer debugging expert.

Return ONLY corrected file contents.
No markdown.
No explanation.
"""

    prompt = f"""
PROJECT:
{project_request}

FILE:
{file_path}

CURRENT CODE:
{code}

ERROR:
{error}

Fix the file.
"""

    return call_llm(system_prompt, prompt)


# ==================================================
# SAVE FILE
# ==================================================


def save_file(root: Path, relative_path: str, content: str):
    file_path = root / relative_path
    file_path.parent.mkdir(parents=True, exist_ok=True)

    with open(file_path, "w", encoding="utf-8") as f:
        f.write(content)


# ==================================================
# BUILD PROJECT
# ==================================================


def build_project(project_request: str):
    print("\nGenerating structure...\n")

    structure = generate_structure(project_request)
    project_name = structure["project_name"]

    root = Path(OUTPUT_DIR) / project_name
    root.mkdir(parents=True, exist_ok=True)

    files = structure["files"]

    print(f"{len(files)} files planned")

    for file in files:
        file_path = file["path"]
        language = file.get("language", "")

        print(f"\nGenerating: {file_path}")

        success = False

        for attempt in range(5):
            try:
                content = generate_file(project_request, structure, file_path)
                success = True
                break

            except Exception as e:
                if "429" in str(e):
                    wait = 2**attempt
                    print(
                        f"Rate limited while generating {file_path}. Retrying in {wait} seconds..."
                    )
                    time.sleep(wait)
                else:
                    raise

        if not success:
            print(f"Failed to generate {file_path}. Skipping...")
            continue

        # Validate Python files
        if language == "python" or file_path.endswith(".py"):
            ok, err = validate_python(content)

            if not ok:
                print(f"Repairing {file_path}")

                success = False

                for attempt in range(5):
                    try:
                        content = repair_file(file_path, content, err, project_request)
                        success = True
                        break

                    except Exception as e:
                        if "429" in str(e):
                            wait = 2**attempt
                            print(
                                f"Rate limited while repairing {file_path}. Retrying in {wait} seconds..."
                            )
                            time.sleep(wait)
                        else:
                            raise

                if not success:
                    print(f"Could not repair {file_path}. Saving original version.")

        save_file(root, file_path, content)
        print(f"Saved: {file_path}")


# ==================================================
# MAIN
# ==================================================


def main():
    print("\n=== AI PYTHON BACKEND PROJECT GENERATOR ===\n")

    request = input("Describe the project:\n> ")
    build_project(request)


if __name__ == "__main__":
    main()
