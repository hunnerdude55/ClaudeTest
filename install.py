#!/usr/bin/env python3
"""
LOCA Installer — Local Offline Coding Agent
Sets up the 'loca' command so you can type it from any directory.

Prerequisites (install these first):
  1. Python 3.10+   — https://python.org
  2. Git             — https://git-scm.com
  3. Ollama          — https://ollama.com/download
  4. Aider           — pipx install aider-chat

Pre-download models (do this before first use):
  ollama pull qwen2.5-coder:32b
  ollama pull qwen2.5-coder:7b
"""

import os
import sys
import shutil
import stat
import subprocess
from pathlib import Path


def install_windows():
    """Install on Windows by copying to a Scripts directory on PATH."""
    scripts_dir = Path(sys.executable).parent / "Scripts"
    if not scripts_dir.exists():
        scripts_dir = Path.home() / "AppData" / "Local" / "Programs" / "Python" / "Scripts"
        scripts_dir.mkdir(parents=True, exist_ok=True)

    source = Path(__file__).parent / "loca.py"
    dest = scripts_dir / "loca.py"

    shutil.copy2(source, dest)
    print(f"  ✓ Copied loca.py to {dest}")

    # Batch wrapper (cmd.exe)
    bat_dest = scripts_dir / "loca.bat"
    bat_content = f'@echo off\npython "{dest}" %*\n'
    with open(bat_dest, "w") as f:
        f.write(bat_content)
    print(f"  ✓ Created {bat_dest}")

    # PowerShell wrapper
    ps_dest = scripts_dir / "loca.ps1"
    ps_content = f'python "{dest}" @args\n'
    with open(ps_dest, "w") as f:
        f.write(ps_content)
    print(f"  ✓ Created {ps_dest}")

    print()
    print(f"  Make sure {scripts_dir} is in your PATH.")
    print("  Then restart your terminal and type: loca")


def install_unix():
    """Install on Linux/macOS by symlinking to ~/.local/bin."""
    local_bin = Path.home() / ".local" / "bin"
    local_bin.mkdir(parents=True, exist_ok=True)

    source = Path(__file__).parent / "loca.py"
    dest = local_bin / "loca"

    source.chmod(source.stat().st_mode | stat.S_IEXEC)

    if dest.exists() or dest.is_symlink():
        dest.unlink()

    try:
        dest.symlink_to(source.resolve())
        print(f"  ✓ Symlinked {dest} -> {source.resolve()}")
    except OSError:
        shutil.copy2(source, dest)
        dest.chmod(dest.stat().st_mode | stat.S_IEXEC)
        print(f"  ✓ Copied loca to {dest}")

    path_dirs = os.environ.get("PATH", "").split(os.pathsep)
    if str(local_bin) not in path_dirs:
        shell = os.environ.get("SHELL", "")
        rc_file = "~/.zshrc" if "zsh" in shell else "~/.bashrc"
        print()
        print(f"  ⚠  {local_bin} may not be in your PATH.")
        print(f"  Add this to {rc_file}:")
        print(f'    export PATH="$HOME/.local/bin:$PATH"')
        print(f"  Then run: source {rc_file}")
    print()
    print("  Done! Restart your terminal and type: loca")


def main():
    print()
    print("  ⚡ LOCA Installer — Local Offline Coding Agent")
    print("  ─" * 24)
    print()

    prereqs_ok = True

    # Check Python
    print(f"  ✓ Python {sys.version.split()[0]}")

    # Check Git
    try:
        subprocess.run(["git", "--version"], capture_output=True, check=True)
        print("  ✓ Git found")
    except (FileNotFoundError, subprocess.CalledProcessError):
        print("  ✗ Git not found — install from https://git-scm.com")
        prereqs_ok = False

    # Check Ollama
    try:
        subprocess.run(["ollama", "--version"], capture_output=True, check=True)
        print("  ✓ Ollama found")
    except (FileNotFoundError, subprocess.CalledProcessError):
        print("  ✗ Ollama not found — install from https://ollama.com/download")
        prereqs_ok = False

    # Check Aider
    try:
        subprocess.run(["aider", "--version"], capture_output=True, check=True)
        print("  ✓ Aider found")
    except (FileNotFoundError, subprocess.CalledProcessError):
        print("  ✗ Aider not found — install with: pipx install aider-chat")
        prereqs_ok = False

    # Check for pre-downloaded models
    print()
    try:
        result = subprocess.run(
            ["ollama", "list"], capture_output=True, text=True, check=True
        )
        models_output = result.stdout.lower()
        if "qwen2.5-coder:32b" in models_output or "qwen2.5-coder-32b" in models_output:
            print("  ✓ qwen2.5-coder:32b model found")
        else:
            print("  ⚠  qwen2.5-coder:32b not downloaded yet")
            print("    Run: ollama pull qwen2.5-coder:32b")

        if "qwen2.5-coder:7b" in models_output or "qwen2.5-coder-7b" in models_output:
            print("  ✓ qwen2.5-coder:7b model found")
        else:
            print("  ⚠  qwen2.5-coder:7b not downloaded yet (needed for architect mode)")
            print("    Run: ollama pull qwen2.5-coder:7b")
    except (FileNotFoundError, subprocess.CalledProcessError):
        print("  ⚠  Could not check models (Ollama not running or not installed)")

    if not prereqs_ok:
        print()
        print("  ⚠  Install missing prerequisites first, then re-run this installer.")
        print("  Continuing with installation anyway...")

    print()

    if sys.platform == "win32":
        install_windows()
    else:
        install_unix()

    print()
    print("  ─" * 24)
    print("  Quick start:")
    print("    1. Pre-download models:  ollama pull qwen2.5-coder:32b")
    print("    2. Go to your project:   cd ~/projects/my-app")
    print("    3. Launch:               loca")
    print()


if __name__ == "__main__":
    main()
