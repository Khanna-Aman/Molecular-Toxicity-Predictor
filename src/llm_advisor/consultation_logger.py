"""
LLM Consultation Logger
=======================
Logs all LLM consultations to markdown files for transparency and review.

File naming: {prefix}_{model}_consultation_{date}_{time}.md
Example: 001_gemini3_consultation_14_Dec_2025_21-35.md
"""

import os
import json
from pathlib import Path
from datetime import datetime
from typing import Optional, Dict, Any


class ConsultationLogger:
    """Logger for LLM consultations."""
    
    def __init__(self, log_dir: str = "llm_consultations"):
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(exist_ok=True)
    
    def _get_next_prefix(self) -> str:
        """Get the next running prefix (001, 002, etc.)."""
        existing = list(self.log_dir.glob("*.md"))
        if not existing:
            return "001"
        
        # Extract prefixes from existing files
        prefixes = []
        for f in existing:
            try:
                prefix = f.name.split("_")[0]
                prefixes.append(int(prefix))
            except (ValueError, IndexError):
                continue
        
        next_num = max(prefixes) + 1 if prefixes else 1
        return f"{next_num:03d}"
    
    def _get_filename(self, model: str) -> str:
        """Generate filename with prefix, model, date and time."""
        prefix = self._get_next_prefix()
        now = datetime.now()
        date_str = now.strftime("%d_%b_%Y")
        time_str = now.strftime("%H-%M")
        return f"{prefix}_{model}_consultation_{date_str}_{time_str}.md"
    
    def log_consultation(
        self,
        model: str,
        system_prompt: str,
        user_prompt: str,
        response: str,
        temperature: float = 0.0,
        max_tokens: int = None,
        additional_params: Dict[str, Any] = None,
        error: str = None,
        thinking_output: str = None,
    ) -> Path:
        """
        Log a consultation to a markdown file.
        
        Args:
            model: Model name (e.g., "gemini3", "claude45")
            system_prompt: The system prompt used
            user_prompt: The user prompt used
            response: The LLM's response
            temperature: Temperature setting
            max_tokens: Max tokens setting
            additional_params: Any other parameters
            error: Error message if failed
            thinking_output: Thinking/reasoning output if available
            
        Returns:
            Path to the log file
        """
        filename = self._get_filename(model)
        filepath = self.log_dir / filename
        
        now = datetime.now()
        
        content = f"""# LLM Consultation Log

**Model:** {model}
**Timestamp:** {now.strftime("%d-%b-%Y %H:%M:%S")}
**Log File:** {filename}

---

## Configuration

| Parameter | Value |
|-----------|-------|
| Temperature | {temperature} |
| Max Tokens | {max_tokens or "default"} |
"""
        
        if additional_params:
            for key, value in additional_params.items():
                content += f"| {key} | {value} |\n"
        
        content += f"""
---

## System Prompt

```
{system_prompt}
```

---

## User Prompt

```
{user_prompt}
```

---

## Response

"""
        
        if error:
            content += f"""### ❌ Error

```
{error}
```
"""
        else:
            if thinking_output:
                content += f"""### 🧠 Thinking Output

```
{thinking_output}
```

### 💬 Final Response

"""
            content += f"""{response}
"""
        
        content += f"""
---

*Logged automatically by ConsultationLogger*
"""
        
        filepath.write_text(content, encoding="utf-8")
        return filepath


# Singleton instance for convenience
_logger = None

def get_logger() -> ConsultationLogger:
    """Get the singleton logger instance."""
    global _logger
    if _logger is None:
        _logger = ConsultationLogger()
    return _logger


def log_consultation(**kwargs) -> Path:
    """Convenience function to log a consultation."""
    return get_logger().log_consultation(**kwargs)

