# WSL2 Project Setup - The Pocket Toxicologist

**Date**: 12-Dec-2024 10:25  
**WSL Distribution**: Ubuntu-22.04  
**Project Location**: `~/projects/pocket-toxicologist/`  
**Status**: ✅ Set Up Complete

## Project Location

**WSL2 Path**: `~/projects/pocket-toxicologist/`

This is in the WSL2 native filesystem for optimal performance.

## Quick Start

### Access Project

**From Windows PowerShell**:
```powershell
wsl -d Ubuntu-22.04
```

**Then in WSL2**:
```bash
cd ~/projects/pocket-toxicologist
source pocket-toxicologist-venv/bin/activate
```

### One-Liner (from PowerShell)
```powershell
wsl -d Ubuntu-22.04 -e bash -c "cd ~/projects/pocket-toxicologist && source pocket-toxicologist-venv/bin/activate && bash"
```

## Current Status

✅ **WSL2**: Ubuntu-22.04 running  
✅ **Python**: 3.10.12  
✅ **Venv**: `pocket-toxicologist-venv` created  
✅ **GPU**: RTX 5090 (24GB) accessible via `nvidia-smi`  
✅ **CUDA**: 12.9 available  

## Next Steps

1. Install PyTorch with CUDA
2. Install PyTorch Geometric
3. Install RDKit
4. Install other dependencies
5. Continue development

---

**Last Updated**: 12-Dec-2024 10:25

