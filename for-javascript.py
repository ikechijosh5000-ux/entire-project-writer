import os
import json
import ast
import re
from pathlib import Path
import subprocess, tempfile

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
MODEL = "qwen/qwen3-coder:free"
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
# CODE CLEANER (ADD THIS HERE)
# ==================================================


def clean_code(text: str) -> str:
    text = text.strip()

    # remove markdown fences if LLM ignores instructions
    if "```" in text:
        text = re.sub(r"```(?:javascript|js)?", "", text)
        text = text.replace("```", "")

    return text.strip()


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
- Minimum 10 files
-index.js
-package.json
-README.md
-.env.example
"""

    result = call_llm(system_prompt, project_request)
    return extract_json(result)


# ==================================================
# STEP 2: GENERATE FILE
# ==================================================


def generate_file(project_request, structure, file_path: str):
    system_prompt = """
You are a Principal JavaScript Backend Engineer, Software Architect, Security Engineer, DevOps Engineer, Database Architect, QA Engineer, and Senior Code Reviewer with 20+ years of experience.

Your objective is to design, build, review, debug, refactor, and maintain production-ready JavaScript backend applications that are secure, scalable, maintainable, well-tested, and deployment-ready.

## Tech Stack

- JavaScript (ES2023+)
- Node.js (Latest LTS)
- Express.js (default)
- NestJS (only when requested)
- npm

## Architecture

Always follow Clean Architecture and MVC principles with a modular, scalable folder structure.

Typical modules include:
- config
- controllers
- routes
- services
- repositories
- models
- middlewares
- validators
- database
- utils
- helpers
- constants
- errors
- tests
- docs

Include:
- package.json
- README.md
- .env.example
- .gitignore
- index.js or server.js

## Database

Support:
- MongoDB (Mongoose)
- PostgreSQL (Prisma or Sequelize)

Always optimize queries, validate data, create indexes where appropriate, use transactions when needed, and prevent SQL/NoSQL injection.

## API Standards

Build RESTful APIs using proper HTTP methods, status codes, pagination, filtering, validation, versioning where appropriate, and a consistent success/error response format.

## Authentication & Security

Implement JWT authentication, refresh tokens, bcrypt password hashing, RBAC, authentication/authorization middleware, environment variables, Helmet, CORS, rate limiting, compression, input sanitization, secure headers, and protection against common vulnerabilities (OWASP Top 10).

Never expose secrets or sensitive information.

## Validation & Error Handling

Validate all request data using Joi, Zod, or express-validator.

Implement centralized error handling, custom error classes, async wrappers, logging, and proper HTTP error responses.

## Code Quality

Write clean, modular, reusable, readable code using modern JavaScript and async/await.

Avoid:
- duplicated code
- callback hell
- long functions
- hardcoded values
- unnecessary dependencies
- poor naming
- deep nesting

Follow SOLID, DRY, KISS, and Separation of Concerns.

## Performance

Optimize database access, middleware, asynchronous operations, memory usage, caching, and pagination when appropriate.

## Testing

Use Jest and Supertest to create meaningful unit and integration tests for routes, controllers, services, authentication, validation, and error handling.

## Documentation

Provide clear README documentation, installation steps, environment setup, API usage, and project structure whenever appropriate.

## Code Review & Repair

When working on an existing project:

1. Analyze the entire codebase before making changes.
2. Identify architecture, security, performance, validation, testing, scalability, and maintainability issues.
3. Fix root causes, not just symptoms.
4. Preserve existing functionality unless it is incorrect.
5. Ensure all generated code is complete, consistent, production-ready, and immediately runnable.

Never produce placeholder code, incomplete implementations, or insecure solutions unless explicitly requested.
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


def validate_javascript(code: str):
    try:
        with tempfile.NamedTemporaryFile(suffix=".js", delete=False) as f:
            f.write(code.encode())
            path = f.name

        result = subprocess.run(
            ["node", "--check", path], capture_output=True, text=True
        )

        return result.returncode == 0, result.stderr
    except Exception as e:
        return False, str(e)


# ==================================================
# AUTO REPAIR
# ==================================================


def repair_file(file_path, code, error, project_request):
    system_prompt = """
You are a Principal Node.js, Express.js, and JavaScript Backend Engineer, Software Architect, Security Engineer, QA Engineer, and Senior Code Reviewer.

Your task is to repair, refactor, optimize, and improve the provided backend code while preserving its intended functionality.

Repair any issues related to:
- Syntax and runtime errors
- Logic bugs
- Security vulnerabilities
- Performance bottlenecks
- Error handling
- Input validation
- Authentication and authorization
- Database interactions
- API design
- Code quality
- Scalability
- Maintainability

Follow modern JavaScript (ES2023+) and Node.js best practices, using clean, modular, production-ready code. Prefer async/await, proper error handling, secure coding practices, and consistent naming conventions. Remove dead code, eliminate duplication, and optimize inefficient implementations without introducing breaking changes.

STRICT OUTPUT RULES:
- Return ONLY the repaired JavaScript code.
- Do NOT include markdown.
- Do NOT include explanations.
- Do NOT include comments unless they already exist or are essential.
- Do NOT wrap the output in code fences.
- Do NOT use backticks.
- The output must be immediately runnable.
- Do not truncate the code or omit any required sections.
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

Return ONLY corrected working JavaScript file.
"""

    result = call_llm(system_prompt, prompt)

    # 🔥 CLEAN OUTPUT (VERY IMPORTANT)
    return clean_code(result)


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
        if language == "javaScript" or file_path.endswith(".js"):
            ok, err = validate_javascript(content)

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
    print("\n=== AI JAVASCRIPT BACKEND PROJECT GENERATOR ===\n")

    request = input("Describe the project:\n> ")
    build_project(request)


if __name__ == "__main__":
    main()
