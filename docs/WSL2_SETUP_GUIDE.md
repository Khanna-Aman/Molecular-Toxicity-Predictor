# WSL2 Setup Guide - The Pocket Toxicologist

**Date**: 12-Dec-2024 10:18  
**Project**: The Pocket Toxicologist  
**WSL Distribution**: Ubuntu-22.04 (existing installation)  
**Purpose**: Set up WSL2 with Ubuntu for optimal ML/AI development

## Overview

This guide uses the existing **Ubuntu-22.04** WSL2 distribution for The Pocket Toxicologist project. The project is set up in WSL2's native filesystem for better performance.

## Prerequisites

- ✅ Windows 11
- ✅ WSL2 installed
- ✅ Ubuntu-22.04 distribution (existing)
- ✅ NVIDIA GPU with drivers (RTX 5090)
- ✅ Internet connection

## Project Location

**WSL2 Project Path**: `~/projects/pocket-toxicologist/`

This is in the WSL2 filesystem (not Windows filesystem) for better performance.

## Step-by-Step Setup

### Step 1: Verify Ubuntu-22.04

**Check WSL distributions**:
```powershell
wsl --list --verbose
```

You should see:
```
Ubuntu-22.04      Running/Stopped    2
```

### Step 2: Access Ubuntu-22.04

**From PowerShell**:
```powershell
wsl -d Ubuntu-22.04
```

**Or set as default**:
```powershell
wsl --set-default Ubuntu-22.04
wsl
```

### Step 3: Update Ubuntu (if needed)

```bash
sudo apt update
sudo apt upgrade -y
```

### Step 4: Install Python and Essential Tools

```bash
# Install Python 3.10+ and pip
sudo apt install python3 python3-pip python3-venv -y

# Verify installation
python3 --version
pip3 --version
```

### Step 5: Verify GPU Access

```bash
nvidia-smi
```

Should show your RTX 5090 GPU. If not, ensure NVIDIA drivers for WSL2 are installed on Windows.

### Step 6: Set Up Project in WSL2

**Project is located at**: `~/projects/pocket-toxicologist/`

**Navigate to project**:
```bash
cd ~/projects/pocket-toxicologist
```

**Activate virtual environment**:
```bash
source pocket-toxicologist-venv/bin/activate
```

**Upgrade pip**:
```bash
pip install --upgrade pip
```

### Step 6: Install PyTorch with CUDA

```bash
# Install PyTorch with CUDA 12.1 support
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121
```

### Step 7: Verify Installation

```bash
# Test PyTorch and GPU
python3 -c "import torch; print(f'PyTorch: {torch.__version__}'); print(f'CUDA Available: {torch.cuda.is_available()}'); print(f'GPU: {torch.cuda.get_device_name(0) if torch.cuda.is_available() else \"N/A\"}')"
```

## VS Code Integration

1. **Install WSL Extension** in VS Code:
   - Open VS Code
   - Go to Extensions
   - Search for "WSL"
   - Install "Remote - WSL" extension

2. **Open Project in WSL**:
   - Press `Ctrl+Shift+P`
   - Type "WSL: Connect to WSL"
   - Select your Ubuntu distribution
   - Open the project folder

## Project Structure in WSL2

**Project Location**: `~/projects/pocket-toxicologist/`

This is in the WSL2 native filesystem (not Windows filesystem) for:
- ✅ Better performance (no Windows/WSL boundary)
- ✅ Faster file I/O
- ✅ Better compatibility with Linux tools
- ✅ Standard Linux development workflow

**Directory Structure**:
```
~/projects/pocket-toxicologist/
├── pocket-toxicologist-venv/  # Virtual environment
├── src/                        # Source code (to be created)
├── data/                       # Data files
├── notebooks/                  # Jupyter notebooks
└── ...
```

## Activation Commands

**In WSL2 (Ubuntu-22.04)**:
```bash
# Access WSL2
wsl -d Ubuntu-22.04
# or if set as default:
wsl

# Navigate to project
cd ~/projects/pocket-toxicologist

# Activate virtual environment
source pocket-toxicologist-venv/bin/activate
```

**From Windows PowerShell** (one-liner):
```powershell
wsl -d Ubuntu-22.04 -e bash -c "cd ~/projects/pocket-toxicologist && source pocket-toxicologist-venv/bin/activate && bash"
```

## Troubleshooting

### GPU Not Detected in WSL2
- Ensure NVIDIA driver for WSL2 is installed on Windows
- Restart WSL2: `wsl --shutdown` then restart Ubuntu
- Check: `nvidia-smi` in WSL2

### Permission Issues
- Use `sudo` for system-level operations
- Check file permissions: `ls -la`

### Slow File Access
- Consider moving project to WSL2 filesystem: `~/projects/`
- Or use WSL2 filesystem for large data files

## Accessing Windows Files (if needed)

If you need to access files from Windows:
```bash
# Windows files are mounted at /mnt/c/
cd /mnt/c/_VK_Code/9999-Aman-Projects/01-Molecular\ Toxicity\ Predictor
```

**Note**: For better performance, work in WSL2 filesystem (`~/projects/pocket-toxicologist/`)

## Next Steps

After WSL2 setup:
1. ✅ Verify GPU access (`nvidia-smi`)
2. ✅ Install PyTorch with CUDA
3. ✅ Install PyTorch Geometric
4. ✅ Install RDKit
5. ✅ Install other dependencies
6. ✅ Continue with project development

---

**Status**: Using existing Ubuntu-22.04  
**Project Location**: `~/projects/pocket-toxicologist/`  
**Last Updated**: 12-Dec-2024 10:18

