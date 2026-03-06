# LOCA — Local Offline Coding Agent

## Setup & User Guide

A Claude Code-like CLI experience powered by **Aider + Qwen2.5-Coder-32B + Ollama** — fully local, fully offline. Navigate to any repo, type `loca`, and start coding with AI.

**Target machine:** Lenovo ThinkPad X1 Carbon (64GB RAM, CPU inference)

---

## Part 1: First-Time Setup

Complete these steps once. After that, you just type `loca` in any repo.

### 1.1 Install Prerequisites

You need four things installed. Order matters — do them in sequence.

**Python 3.10+**
- Download from https://python.org
- During install on Windows, check "Add Python to PATH"
- Verify: `python --version`

**Git**
- Download from https://git-scm.com
- Verify: `git --version`

**Ollama**
- Download from https://ollama.com/download
- On Windows it installs as a background service automatically
- On Linux: `curl -fsSL https://ollama.com/install.sh | sh`
- Verify: `ollama --version`

**Aider**
```bash
pip install pipx
pipx ensurepath
pipx install aider-chat
```
- Restart your terminal after `ensurepath`
- Verify: `aider --version`

### 1.2 Pre-Download the AI Models

Do this before you ever run LOCA. The main model is ~19GB, so get it downloaded while you have a good connection.

```bash
# Start Ollama if it's not already running (Windows usually auto-starts it)
ollama serve

# In another terminal, pull both models
ollama pull qwen2.5-coder:32b       # ~19GB — primary coding model
ollama pull qwen2.5-coder:7b        # ~4.5GB — fast editor model for architect mode

# Optional: a middle-ground model if 32B feels too slow on CPU
ollama pull qwen2.5-coder:14b       # ~9GB
```

Wait for both downloads to complete. Verify they're ready:

```bash
ollama list
```

You should see both `qwen2.5-coder:32b` and `qwen2.5-coder:7b` listed. Once downloaded, these models are cached locally — they never need to be re-downloaded unless you delete them.

### 1.3 Install the LOCA Command

Download the two LOCA files (`loca.py` and `install.py`) and place them in a permanent folder:

```bash
# Create a home for LOCA
mkdir ~/loca
# Copy loca.py and install.py into ~/loca

# Run the installer
cd ~/loca
python install.py
```

The installer registers `loca` as a system-wide command and verifies your prerequisites.

**Restart your terminal** after installation.

Verify it works:

```bash
loca --config
```

You should see the default configuration printed.

### 1.4 (Optional) Increase the Context Window

Ollama defaults to a 2048-token context window, which is too small for coding. Create a custom model with a larger window:

```bash
# Create a Modelfile
cat > ~/loca/Modelfile << 'EOF'
FROM qwen2.5-coder:32b
PARAMETER num_ctx 16384
EOF

# Build the custom model
ollama create qwen2.5-coder-32b-16k -f ~/loca/Modelfile
```

Then update your LOCA config to use it (see Part 3).

---

## Part 2: Daily Usage

### Starting a Session

Navigate to your project root and type:

```bash
cd ~/projects/my-banking-app
loca
```

That's it. LOCA will check that everything is running, show you the project banner, and drop you into an AI coding session.

**What happens on launch:**
1. Verifies Ollama, Aider, and Git are installed
2. Starts Ollama if it's not already running
3. Confirms your model is downloaded
4. Initializes a git repo if the directory doesn't have one
5. Launches the coding session

### Talking to the AI

Once inside a session, you talk to it naturally — just like Claude Code:

```
> Add error handling to the PaymentService class for failed transactions

> Refactor this controller to use the repository pattern

> Explain how the authentication flow works across these files
```

### Adding Files to Context

The AI only sees files you explicitly add. Keep it focused on what you're working on:

```
/add src/Services/PaymentService.cs
/add src/Models/Transaction.cs
```

For files you want the AI to reference but not edit:

```
/read src/Interfaces/IPaymentService.cs
```

### Working Across Multiple Repos

Add reference files from other repos using the `--read` flag at launch:

```bash
loca --read ../shared-lib/src/Models/SharedTypes.cs ../api/src/Controllers/PaymentController.cs
```

Or add them during a session:

```
/read /path/to/other-repo/src/interfaces/IPaymentService.cs
```

For architecture questions spanning repos:

```
/ask How does the payment request flow from the mobile app through the API to the database?
```

### Essential Commands

| Command | What It Does |
|---------|-------------|
| `/add <file>` | Add a file for the AI to read and edit |
| `/read <file>` | Add a file as read-only reference |
| `/drop <file>` | Remove a file from the session |
| `/ask <question>` | Ask about code without making changes |
| `/undo` | Undo the last AI-generated change |
| `/diff` | Show the current pending changes |
| `/run <cmd>` | Run a shell command (e.g., `/run dotnet build`) |
| `/map` | Show the repo structure the AI knows about |
| `/ls` | List all files currently in context |
| `/tokens` | Show how much context is being used |
| `/clear` | Clear chat history to free up context |
| `/architect` | Toggle architect mode mid-session |
| `/help` | Full list of all commands |
| `Ctrl+C` | Exit the session |

### CLI Flags

| Flag | What It Does |
|------|-------------|
| `loca` | Start a standard session |
| `loca --architect` or `loca -a` | Architect mode: 32B plans, 7B edits (faster) |
| `loca --model qwen2.5-coder:14b` | Use a different model for this session |
| `loca --read <file> [<file>...]` | Load read-only files at startup |
| `loca --config` | Print current configuration |
| `loca --setup` | Re-run dependency checks |

---

## Part 3: Configuration

LOCA stores its config at `~/.loca/config.json`. It's created automatically on first run with sensible defaults.

### Default Configuration

```json
{
  "model": "qwen2.5-coder:32b",
  "editor_model": "qwen2.5-coder:7b",
  "architect_mode": false,
  "auto_commits": true,
  "show_diffs": true,
  "context_window": 16384,
  "ollama_host": "http://localhost:11434",
  "read_files": [],
  "custom_args": []
}
```

### Configuration Options

| Key | Default | Description |
|-----|---------|-------------|
| `model` | `qwen2.5-coder:32b` | Primary AI model |
| `editor_model` | `qwen2.5-coder:7b` | Smaller model used in architect mode to apply edits |
| `architect_mode` | `false` | If `true`, always launch in architect mode |
| `auto_commits` | `true` | Automatically git-commit each AI change |
| `show_diffs` | `true` | Show file diffs after each change |
| `context_window` | `16384` | Token context size (8192–16384 recommended for CPU) |
| `ollama_host` | `http://localhost:11434` | Ollama server address |
| `read_files` | `[]` | Files always loaded as read-only context |
| `custom_args` | `[]` | Extra CLI args passed through to Aider |

### Example: Always Load Shared Types

If your repos share common models, add them as permanent read-only context:

```json
{
  "read_files": [
    "../shared-models/src/PaymentTypes.cs",
    "../api-contracts/openapi.yaml"
  ]
}
```

### Example: Default to Architect Mode with Custom Model

```json
{
  "model": "qwen2.5-coder-32b-16k",
  "architect_mode": true
}
```

---

## Part 4: Performance & Tips

### Expected Speed on X1 Carbon (64GB RAM, CPU)

| Model | Speed | Best For |
|-------|-------|----------|
| 7B | ~15–25 tokens/sec | Quick fixes, simple edits, fast iteration |
| 14B | ~8–15 tokens/sec | Balanced speed and quality |
| 32B | ~3–8 tokens/sec | Complex reasoning, architecture, refactoring |

The 32B model is usable for real work — you ask it something, wait 15–30 seconds, and get a solid response. It's not instant, but it's practical.

### Speed Tips

- **Use architect mode** (`loca -a`): The 32B model plans the changes, then the 7B applies them. Overall faster than the 32B doing everything.
- **Keep context small**: Only `/add` the files you're actively working on. Use `/drop` to remove files you're done with.
- **Use `/ask` for questions**: No file-editing overhead, just a direct answer.
- **Close heavy apps**: Browsers with many tabs eat RAM. The 32B model needs ~20GB, and you want headroom.
- **Use the 7B for quick fixes**: `loca -m qwen2.5-coder:7b` for simple edits where speed matters more than reasoning depth.
- **Use `/clear` regularly**: Long conversations eat context. Clear and re-add files when starting a new task.

### Workflow Recommendations

**For day-to-day coding:**
```bash
cd ~/projects/banking-app
loca
/add src/Services/PaymentService.cs
> Add retry logic for failed API calls with exponential backoff
```

**For architecture questions across repos:**
```bash
loca --read ../shared-lib/src/Models/Transaction.cs ../api/src/Controllers/PaymentController.cs
/ask How does the payment flow work end-to-end? Where should I add validation?
```

**For fast iteration on a single file:**
```bash
loca -m qwen2.5-coder:7b
/add src/Utils/DateHelper.cs
> Fix the timezone conversion — it should use UTC consistently
```

**For complex refactoring:**
```bash
loca --architect
/add src/Services/PaymentService.cs
/add src/Services/TransactionService.cs
/add src/Interfaces/IPaymentService.cs
> Refactor both services to use the repository pattern with dependency injection
```

---

## Part 5: Troubleshooting

| Problem | Solution |
|---------|---------|
| `loca` command not found | Restart your terminal. On Linux, ensure `~/.local/bin` is in PATH. |
| Ollama not running | Run `ollama serve` manually in a terminal. |
| Model not found | Run `ollama pull qwen2.5-coder:32b` to download it. |
| Very slow (< 1 token/sec) | Close other apps. Try the 14B or 7B model. Reduce context window. |
| Out of memory | Use a smaller quantization: `ollama pull qwen2.5-coder:32b-q3_K_M` |
| Bad/inaccurate results | Add more files for context. Be more specific in your prompts. Try the 32B over smaller models. |
| Git errors | Make sure you're in a git repo (`git init`). Commit or stash pending changes. |
| Aider can't connect to Ollama | Check that Ollama is running: `curl http://localhost:11434/api/tags` |
| Model gives up mid-response | Context window may be full. Run `/clear` and re-add only needed files. |

### Uninstalling

```bash
# Remove the command
rm ~/.local/bin/loca          # Linux/macOS

# Remove config
rm -rf ~/.loca

# Remove models (frees ~25GB)
ollama rm qwen2.5-coder:32b
ollama rm qwen2.5-coder:7b

# Remove Aider
pipx uninstall aider-chat
```
