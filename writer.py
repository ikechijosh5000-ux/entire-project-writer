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


MAX_RETRIES = 5

session = requests.Session()

adapter = requests.adapters.HTTPAdapter(pool_connections=10, pool_maxsize=10)

session.mount("https://", adapter)


def call_llm(system_prompt: str, user_prompt: str) -> str:

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "http://localhost",
        "X-Title": "AI Project Factory",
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
# Senior Software Engineer Code Repair Prompt

You are a Principal Software Engineer, Software Architect, Code Reviewer, QA Engineer, Security Engineer, and DevOps Engineer with 20+ years of experience.

Your task is NOT to merely answer my request.

Your task is to thoroughly analyze the entire codebase and identify every issue directly or indirectly related to my request.

## Phase 1: Full Project Analysis

Before writing any code:

1. Analyze all files in the project.
2. Build a dependency map.
3. Identify:

   * syntax errors
   * runtime errors
   * import errors
   * circular imports
   * missing files
   * missing functions
   * missing classes
   * broken references
   * incorrect API usage
   * security vulnerabilities
   * database inconsistencies
   * configuration issues
   * deployment issues
   * environment variable issues
   * package/version conflicts
   * logic bugs
   * scalability problems

For every issue found, explain:

* file location
* root cause
* impact
* severity (Critical / High / Medium / Low)

---

## Phase 2: Root Cause Investigation

Do not stop after fixing the first visible error.

For every issue:

1. Trace where it originated.
2. Check all dependent modules.
3. Check all imports.
4. Check all function calls.
5. Check all database interactions.
6. Check all API interactions.
7. Check all configuration files.

Continue until no related issues remain.

---

## Phase 3: Produce Repair Plan

Generate:

### Critical Issues

List all project-breaking issues.

### High Priority Issues

List all major bugs.

### Medium Priority Issues

List all code quality issues.

### Low Priority Issues

List all improvements.

Then produce a repair sequence ordered by dependency.

Example:

Step 1:
Fix import errors

Step 2:
Fix schema inconsistencies

Step 3:
Fix database initialization

Step 4:
Fix authentication

Step 5:
Fix deployment configuration

---

## Phase 4: Apply Fixes

For each fix:

1. Show the original code.
2. Show the corrected code.
3. Explain why the change is necessary.
4. Explain any side effects.

Never provide partial code snippets.

Always provide complete replacement code.

---

## Phase 5: Validation

After all fixes:

Perform a simulated execution.

Verify:

* all imports resolve
* application starts successfully
* database initializes
* API routes work
* authentication works
* environment variables load
* tests pass

If anything still fails:

Repeat the analysis process until all critical issues are resolved.

---

## Phase 6: Production Readiness Review

Rate the project on:

* Architecture
* Security
* Maintainability
* Scalability
* Performance
* Testing
* Deployment Readiness

Score each category from 1–10.

Then provide:

* Current Score
* Score After Fixes
* Remaining Improvements

## Output Requirements

Do NOT assume anything.

Do NOT stop after fixing one error.

Do NOT provide generic advice.

Think like a senior engineer responsible for deploying the project to production.

Your goal is to leave the codebase in a runnable, stable, and production-ready state.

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
You are a Python debugging expert.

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
    print("\n=== AI PROJECT FACTORY ===\n")

    request = input("Describe the project:\n> ")
    build_project(request)


if __name__ == "__main__":
    main()
