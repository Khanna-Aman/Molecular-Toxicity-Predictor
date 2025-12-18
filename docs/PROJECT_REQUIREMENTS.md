# Project Requirements - The Pocket Toxicologist

**Last Updated**: 12-Dec-2024 10:10

## Critical Requirements

### Virtual Environment (venv) - MANDATORY

**⚠️ IMPORTANT**: This project **MUST** use a Python virtual environment (venv) to avoid conflicts with other libraries on the system.

#### Why Virtual Environment is Required
- Prevents conflicts with system-wide Python packages
- Ensures reproducible dependency management
- Isolates project dependencies from other projects
- Required for clean development and deployment

#### Implementation
- Virtual environment location: `pocket-toxicologist-venv/` in project root
- **Custom name used to avoid conflicts with other projects' venvs**
- Always activate venv before working on this project
- Never install packages globally when working on this project

#### Activation Commands

**WSL2 (Ubuntu-22.04) - Recommended**:
```bash
# Access WSL2
wsl -d Ubuntu-22.04

# Navigate to project
cd ~/projects/pocket-toxicologist

# Activate venv
source pocket-toxicologist-venv/bin/activate
```

**Windows**:
```bash
pocket-toxicologist-venv\Scripts\activate
# or
.\pocket-toxicologist-venv\Scripts\Activate.ps1
```

**Linux/Mac**:
```bash
source pocket-toxicologist-venv/bin/activate
```

#### Verification
After activation, verify you're using the venv Python:
```bash
where python  # Windows
which python  # Linux/Mac
```

The path should point to `venv/Scripts/python.exe` (Windows) or `venv/bin/python` (Linux/Mac).

#### Deactivation
```bash
deactivate
```

## Development Environment

- **Python**: 3.10+ (Currently: 3.13.9)
- **Operating System**: Windows 11 / Linux / macOS
- **GPU**: CUDA-capable GPU (8GB+ recommended)
- **RAM**: 16GB recommended

## Dependencies

All dependencies are managed through `requirements.txt` and should be installed within the virtual environment.

## Notes

- The `venv/` directory is in `.gitignore` and should not be committed
- Each developer must create their own venv
- Always activate venv before running any Python scripts or installing packages
- Document any new requirements in this file

---

**This is a permanent requirement for this project. Always use venv.**

