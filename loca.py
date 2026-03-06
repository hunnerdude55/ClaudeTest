#!/usr/bin/env python3
"""
LOCA — Local Offline Coding Agent
A Claude Code-like interface for local AI coding assistance.
Uses Aider + Qwen2.5-Coder via Ollama for fully offline AI-assisted coding.

Usage:
    Navigate to your project root and type: loca
"""

import argparse
import subprocess
import shutil
import sys
import os
import json
from pathlib import Path

# ─── Configuration ───────────────────────────────────────────────────────────

DEFAULT_MODEL = "qwen2.5-coder:32b"
EDITOR_MODEL = "qwen2.5-coder:7b"
OLLAMA_HOST = "http://localhost:11434"

CONFIG_DIR = Path.home() / ".loca"
CONFIG_FILE = CONFIG_DIR / "config.json"

DEFAULT_CONFIG = {
    "model": DEFAULT_MODEL,
    "editor_model": EDITOR_MODEL,
    "architect_mode": False,
    "auto_commits": True,
    "show_diffs": True,
    "context_window": 16384,
    "ollama_host": OLLAMA_HOST,
    "read_files": [],
    "custom_args": [],
}

# ─── Helpers ─────────────────────────────────────────────────────────────────


def load_config() -> dict:
    """Load config from ~/.loca/config.json, creating defaults if needed."""
    CONFIG_DIR.mkdir(exist_ok=True)
    if CONFIG_FILE.exists():
        try:
            with open(CONFIG_FILE) as f:
                user_config = json.load(f)
            merged = {**DEFAULT_CONFIG, **user_config}
            return merged
        except (json.JSONDecodeError, IOError):
            print(f"  ⚠  Warning: Could not parse {CONFIG_FILE}, using defaults.")
    with open(CONFIG_FILE, "w") as f:
        json.dump(DEFAULT_CONFIG, f, indent=2)
    return DEFAULT_CONFIG.copy()


def check_dependency(name: str, check_cmd: list[str]) -> bool:
    """Check if a CLI tool is available."""
    try:
        subprocess.run(
            check_cmd,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=10,
        )
        return True
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return False


def is_ollama_running() -> bool:
    """Check if the Ollama server is responding."""
    try:
        import urllib.request
        req = urllib.request.Request(f"{OLLAMA_HOST}/api/tags", method="GET")
        with urllib.request.urlopen(req, timeout=5) as resp:
            return resp.status == 200
    except Exception:
        return False


def start_ollama():
    """Attempt to start the Ollama service."""
    print("  ⏳ Starting Ollama service...")
    try:
        if sys.platform == "win32":
            subprocess.Popen(
                ["ollama", "serve"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                creationflags=subprocess.CREATE_NO_WINDOW,
            )
        else:
            subprocess.Popen(
                ["ollama", "serve"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
        import time
        for _ in range(15):
            time.sleep(1)
            if is_ollama_running():
                print("  ✓ Ollama is running.")
                return True
        print("  ✗ Ollama failed to start in time.")
        return False
    except FileNotFoundError:
        return False


def is_model_available(model: str) -> bool:
    """Check if the specified model is already pulled in Ollama."""
    try:
        import urllib.request
        req = urllib.request.Request(f"{OLLAMA_HOST}/api/tags", method="GET")
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode())
            models = [m["name"] for m in data.get("models", [])]
            return model in models or f"{model}:latest" in models
    except Exception:
        return False


def pull_model(model: str):
    """Pull a model via Ollama CLI."""
    print(f"  ⏳ Pulling {model} (this may take a while)...")
    try:
        subprocess.run(["ollama", "pull", model], check=True)
        print(f"  ✓ Model {model} is ready.")
    except subprocess.CalledProcessError:
        print(f"  ✗ Failed to pull {model}.")
        sys.exit(1)


def is_git_repo() -> bool:
    """Check if the current directory is inside a git repository."""
    try:
        subprocess.run(
            ["git", "rev-parse", "--is-inside-work-tree"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=True,
        )
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        return False


def get_repo_name() -> str:
    """Get the name of the current git repo or directory."""
    try:
        result = subprocess.run(
            ["git", "rev-parse", "--show-toplevel"],
            capture_output=True,
            text=True,
            check=True,
        )
        return Path(result.stdout.strip()).name
    except (subprocess.CalledProcessError, FileNotFoundError):
        return Path.cwd().name


# ─── Banner ──────────────────────────────────────────────────────────────────


def print_banner(config: dict):
    repo = get_repo_name()
    model_display = config["model"]
    mode = "architect" if config["architect_mode"] else "standard"

    print()
    print("  ╔══════════════════════════════════════════════════╗")
    print("  ║            ⚡ LOCA                               ║")
    print("  ║       Local Offline Coding Agent                 ║")
    print("  ╚══════════════════════════════════════════════════╝")
    print()
    print(f"  📂 Project:  {repo}")
    print(f"  🤖 Model:    {model_display}")
    print(f"  ⚙  Mode:     {mode}")
    print(f"  📁 CWD:      {Path.cwd()}")
    print()


# ─── Main ────────────────────────────────────────────────────────────────────


def main():
    parser = argparse.ArgumentParser(
        prog="loca",
        description="LOCA — Local Offline Coding Agent. Claude Code-like AI assistant using local models.",
    )
    parser.add_argument(
        "-m", "--model",
        help=f"Override the model (default: {DEFAULT_MODEL})",
    )
    parser.add_argument(
        "-a", "--architect",
        action="store_true",
        help="Use architect mode (32B plans, 7B edits)",
    )
    parser.add_argument(
        "-r", "--read",
        nargs="+",
        metavar="FILE",
        help="Add read-only reference files for cross-repo context",
    )
    parser.add_argument(
        "--config",
        action="store_true",
        help="Show the current configuration",
    )
    parser.add_argument(
        "--setup",
        action="store_true",
        help="Run dependency checks and model verification",
    )

    args = parser.parse_args()

    config = load_config()

    # ── Show config ──
    if args.config:
        print(f"  Config file: {CONFIG_FILE}")
        print(json.dumps(config, indent=2))
        return

    # ── Dependency checks ──
    print()
    print("  🔍 Checking dependencies...")

    if not check_dependency("ollama", ["ollama", "--version"]):
        print("  ✗ Ollama not found.")
        print("    Install from: https://ollama.com/download")
        sys.exit(1)
    print("  ✓ Ollama installed.")

    if not check_dependency("aider", ["aider", "--version"]):
        print("  ✗ Aider not found.")
        print("    Install with: pipx install aider-chat")
        sys.exit(1)
    print("  ✓ Aider installed.")

    if not check_dependency("git", ["git", "--version"]):
        print("  ✗ Git not found. Aider requires git.")
        sys.exit(1)
    print("  ✓ Git installed.")

    # ── Ensure Ollama is running ──
    if not is_ollama_running():
        if not start_ollama():
            print("  ✗ Could not start Ollama. Run 'ollama serve' manually.")
            sys.exit(1)
    else:
        print("  ✓ Ollama is running.")

    # ── Determine model ──
    model = args.model or config["model"]
    editor_model = config["editor_model"]
    architect_mode = args.architect or config["architect_mode"]

    # ── Check/pull model ──
    if not is_model_available(model):
        print(f"  ⚠  Model '{model}' not found locally.")
        resp = input(f"  Pull {model} now? [Y/n] ").strip().lower()
        if resp in ("", "y", "yes"):
            pull_model(model)
        else:
            print(f"  Aborted. Pull it manually: ollama pull {model}")
            sys.exit(1)
    else:
        print(f"  ✓ Model '{model}' is available.")

    if architect_mode and not is_model_available(editor_model):
        print(f"  ⚠  Editor model '{editor_model}' not found. Pulling...")
        pull_model(editor_model)

    # ── Setup-only mode ──
    if args.setup:
        print()
        print("  ✓ All checks passed. Ready to go!")
        print(f"    Run 'loca' in any git repo to start coding.")
        return

    # ── Check git repo ──
    if not is_git_repo():
        print("  ⚠  Not a git repository. Initializing one...")
        subprocess.run(["git", "init"], check=True, capture_output=True)
        subprocess.run(["git", "add", "."], check=True, capture_output=True)
        subprocess.run(
            ["git", "commit", "-m", "Initial commit (auto-created by LOCA)"],
            check=True,
            capture_output=True,
        )
        print("  ✓ Git repository initialized.")

    # ── Build Aider command ──
    cmd = [
        "aider",
        "--model", f"ollama/{model}",
    ]

    if architect_mode:
        cmd += ["--architect", "--editor-model", f"ollama/{editor_model}"]

    if config.get("auto_commits"):
        cmd.append("--auto-commits")

    if config.get("show_diffs"):
        cmd.append("--show-diffs")

    # Read-only files from CLI or config
    read_files = list(config.get("read_files", []))
    if args.read:
        read_files.extend(args.read)
    for rf in read_files:
        if os.path.exists(rf):
            cmd += ["--read", rf]
        else:
            print(f"  ⚠  Read file not found, skipping: {rf}")

    # Custom args passthrough
    if config.get("custom_args"):
        cmd.extend(config["custom_args"])

    # ── Print banner and launch ──
    config["model"] = model
    config["architect_mode"] = architect_mode
    print_banner(config)
    print("  Launching session... (type /help for commands, Ctrl+C to exit)")
    print("  ─" * 26)
    print()

    try:
        os.execvp("aider", cmd)
    except FileNotFoundError:
        print("  ✗ Failed to launch aider. Is it in your PATH?")
        sys.exit(1)


if __name__ == "__main__":
    main()
