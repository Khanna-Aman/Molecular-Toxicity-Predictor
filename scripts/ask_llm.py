"""
Universal LLM Consultation Script with 3-Way Comparison
========================================================
Usage: python scripts/ask_llm.py <prompt_file> [--claude-only] [--gemini-only] [--with-my-assessment]

Workflow (with --with-my-assessment):
1. Save Augment's assessment FIRST (before seeing other responses)
2. Query Claude 4.5, save response
3. Query Gemini 3, save response
4. All saved to llm_consultations/ with naming:
   - XXX_01_augment_assessment_<datetime>.md
   - XXX_02_claude45_response_<datetime>.md
   - XXX_03_gemini3_response_<datetime>.md
"""
import os
import sys
import re
import argparse
import requests
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent.parent))
from src.llm_advisor.consultation_logger import ConsultationLogger


def parse_prompt_file(filepath: Path) -> dict:
    """Parse a prompt markdown file into components."""
    content = filepath.read_text(encoding="utf-8")

    result = {
        "title": filepath.stem,
        "temperature": 0.0,
        "max_tokens": 8192,
        "system_prompt": "",
        "user_prompt": "",
        "my_assessment": ""
    }

    # Extract config
    config_match = re.search(r"## Config\s*\n(.*?)(?=\n## )", content, re.DOTALL)
    if config_match:
        config_text = config_match.group(1)
        temp_match = re.search(r"temperature:\s*([\d.]+)", config_text)
        if temp_match:
            result["temperature"] = float(temp_match.group(1))
        tokens_match = re.search(r"max_tokens:\s*(\d+)", config_text)
        if tokens_match:
            result["max_tokens"] = int(tokens_match.group(1))

    # Extract system prompt
    sys_match = re.search(r"## System Prompt\s*\n(.*?)(?=\n## User Prompt)", content, re.DOTALL)
    if sys_match:
        result["system_prompt"] = sys_match.group(1).strip()

    # Extract user prompt
    user_match = re.search(r"## User Prompt\s*\n(.*?)(?=\n## My Assessment|$)", content, re.DOTALL)
    if user_match:
        result["user_prompt"] = user_match.group(1).strip()

    # Extract my assessment if present
    my_match = re.search(r"## My Assessment\s*\n(.*?)$", content, re.DOTALL)
    if my_match:
        result["my_assessment"] = my_match.group(1).strip()

    return result


def ask_claude(system_prompt: str, user_prompt: str, temperature: float, max_tokens: int):
    """Ask Claude 4.5 via Vertex AI."""
    token = os.environ.get("GCLOUD_TOKEN")
    if not token:
        return None, "GCLOUD_TOKEN not set. Run: $env:GCLOUD_TOKEN = $(gcloud auth print-access-token)"
    
    project = os.environ.get("GOOGLE_CLOUD_PROJECT", "vk-genai")
    url = f"https://us-east5-aiplatform.googleapis.com/v1/projects/{project}/locations/us-east5/publishers/anthropic/models/claude-3-5-sonnet-v2@20241022:rawPredict"
    
    response = requests.post(url, 
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
        json={
            "anthropic_version": "vertex-2023-10-16",
            "max_tokens": max_tokens,
            "temperature": temperature,
            "system": system_prompt,
            "messages": [{"role": "user", "content": user_prompt}]
        })
    
    if response.status_code != 200:
        return None, f"HTTP {response.status_code}: {response.text[:200]}"
    
    return response.json().get("content", [{}])[0].get("text", ""), None


def ask_gemini(system_prompt: str, user_prompt: str, temperature: float, max_tokens: int):
    """Ask Gemini 3 Pro via Vertex AI. Uses max 65535 tokens for Gemini."""
    from google import genai
    from google.genai import types

    project = os.environ.get("GOOGLE_CLOUD_PROJECT", "vk-genai")
    client = genai.Client(vertexai=True, project=project, location="global")

    # Gemini 3 Pro supports up to 65535 output tokens
    gemini_max_tokens = min(max_tokens, 65535) if max_tokens else 65535

    response = client.models.generate_content(
        model="gemini-3-pro-preview",
        contents=[types.Content(role="user", parts=[types.Part(text=user_prompt)])],
        config=types.GenerateContentConfig(
            temperature=temperature,
            max_output_tokens=gemini_max_tokens,
            system_instruction=[types.Part(text=system_prompt)],
            thinking_config=types.ThinkingConfig(thinking_level="HIGH"),
        ),
    )
    return response.text, None


class ThreeWayLogger(ConsultationLogger):
    """Extended logger for 3-way comparisons (Augment, Claude, Gemini)."""

    def __init__(self, log_dir: str = "llm_consultations"):
        super().__init__(log_dir)
        self._current_prefix = None

    def start_comparison(self) -> str:
        """Start a new 3-way comparison, returns the prefix."""
        self._current_prefix = self._get_next_prefix()
        return self._current_prefix

    def _make_filename(self, step: str, model: str) -> str:
        """Generate filename: XXX_YY_model_datetime.md"""
        now = datetime.now()
        date_str = now.strftime("%d_%b_%Y_%H-%M")
        return f"{self._current_prefix}_{step}_{model}_{date_str}.md"

    def log_assessment(self, step: str, model: str, prompt: dict, response: str, error: str = None) -> Path:
        """Log one step of the comparison."""
        filename = self._make_filename(step, model)
        filepath = self.log_dir / filename

        content = f"""# {model.upper()} Assessment

**Consultation:** {prompt['title']}
**Timestamp:** {datetime.now().strftime("%d-%b-%Y %H:%M:%S")}
**Step:** {step}

---

## System Prompt

```
{prompt['system_prompt']}
```

---

## User Prompt / Question

```
{prompt['user_prompt']}
```

---

## {model.upper()}'s Response

"""
        if error:
            content += f"### ❌ Error\n```\n{error}\n```\n"
        else:
            content += f"{response}\n"

        filepath.write_text(content, encoding="utf-8")
        return filepath


def main():
    parser = argparse.ArgumentParser(description="Query LLMs with a prompt file")
    parser.add_argument("prompt_file", help="Path to prompt file")
    parser.add_argument("--claude-only", action="store_true", help="Only query Claude")
    parser.add_argument("--gemini-only", action="store_true", help="Only query Gemini")
    parser.add_argument("--with-my-assessment", action="store_true", help="Include Augment's assessment first")
    args = parser.parse_args()

    # Find prompt file
    prompt_path = Path(args.prompt_file)
    if not prompt_path.exists():
        prompt_path = Path("prompts/consultations") / args.prompt_file
    if not prompt_path.exists():
        prompt_path = Path("prompts/consultations") / f"{args.prompt_file}.md"
    if not prompt_path.exists():
        print(f"Error: Prompt file not found: {args.prompt_file}")
        sys.exit(1)

    prompt = parse_prompt_file(prompt_path)
    print(f"{'='*70}\nLLM Consultation: {prompt['title']}\n{'='*70}")

    logger = ThreeWayLogger()
    logger.start_comparison()

    # Step 01: My Assessment (if provided in prompt file)
    if args.with_my_assessment and prompt.get("my_assessment"):
        print("\n>>> Step 01: Augment's Assessment (pre-recorded)...")
        log_file = logger.log_assessment("01", "augment", prompt, prompt["my_assessment"])
        print(f"Logged: {log_file}")
        print(f"\n{'='*70}\nAUGMENT'S ASSESSMENT:\n{'='*70}\n{prompt['my_assessment']}")

    # Step 02: Claude
    if not args.gemini_only:
        print("\n>>> Step 02: Asking Claude 4.5...")
        response, error = ask_claude(prompt["system_prompt"], prompt["user_prompt"], prompt["temperature"], prompt["max_tokens"])
        log_file = logger.log_assessment("02", "claude45", prompt, response or "", error)
        print(f"Logged: {log_file}")
        if response:
            print(f"\n{'='*70}\nCLAUDE'S RESPONSE:\n{'='*70}\n{response}")
        else:
            print(f"Error: {error}")

    # Step 03: Gemini
    if not args.claude_only:
        print("\n>>> Step 03: Asking Gemini 3 Pro...")
        try:
            response, error = ask_gemini(prompt["system_prompt"], prompt["user_prompt"], prompt["temperature"], prompt["max_tokens"])
            log_file = logger.log_assessment("03", "gemini3", prompt, response or "", error)
            print(f"Logged: {log_file}")
            print(f"\n{'='*70}\nGEMINI'S RESPONSE:\n{'='*70}\n{response}")
        except Exception as e:
            logger.log_assessment("03", "gemini3", prompt, "", str(e))
            print(f"Error: {e}")


if __name__ == "__main__":
    main()

