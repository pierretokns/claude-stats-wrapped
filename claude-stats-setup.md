# Claude Code Stats Wrapped — Setup & Usage Guide

## Overview

This package extends Claude Code's `/stats` command with **per-project**, **per-branch**, and **per-file** telemetry. It includes:

1. **`stats-wrapped.md`** — Custom slash command (place in `.claude/commands/`)
2. **`claude-tel-wrap.sh`** — Telemetry wrapper script (optional, for deeper logging)
3. **`analyze-telemetry.py`** — Aggregation and reporting script
4. **`README.md`** (this file) — Setup instructions

---

## Quick Start

### Option A: Use the Slash Command Alone (Recommended for Beginners)

1. **Create the command directory:**
   ```bash
   mkdir -p .claude/commands
   ```

2. **Copy the command file:**
   ```bash
   cp stats-wrapped.md .claude/commands/
   ```

3. **Run it in Claude Code:**
   ```
   > /stats-wrapped
   ```

   For JSON output:
   ```
   > /stats-wrapped --json
   ```

   For last 7 days only:
   ```
   > /stats-wrapped --last 7
   ```

**Pros:** No setup, uses git data, works immediately.
**Cons:** Requires git history; doesn't track tokens across sessions (best-effort approximation).

---

### Option B: Enable Telemetry Wrapper + Analysis (Advanced)

Use this if you want **persistent, cross-session token tracking**.

#### Step 1: Install the Wrapper

```bash
# 1. Copy wrapper to your local bin
cp claude-tel-wrap.sh ~/.local/bin/claude-wrapped
chmod +x ~/.local/bin/claude-wrapped

# 2. Create an alias (add to ~/.bashrc or ~/.zshrc)
alias claude='~/.local/bin/claude-wrapped'

# 3. Optionally, set the real Claude binary path (if not in PATH)
export CLAUDE_BIN=$(which claude)  # or /opt/claude/bin/claude

# 4. Verify
source ~/.bashrc  # or ~/.zshrc
claude --version
```

The wrapper will log telemetry to `~/.claude/telemetry.jsonl` automatically on each invocation.

#### Step 2: Install Analysis Script

```bash
cp analyze-telemetry.py ~/.local/bin/claude-analyze
chmod +x ~/.local/bin/claude-analyze

# Requires: Python 3.8+, jq (for JSON processing)
# Install dependencies:
pip install --user click pyyaml pandas
```

#### Step 3: Run Analysis

```bash
# Generate full report
claude-analyze --report

# JSON output for integration
claude-analyze --json > stats.json

# Filter by branch
claude-analyze --branch main

# Filter by project
claude-analyze --project my-repo

# Last N days
claude-analyze --days 7
```

---

## File Structure

```
.claude/
├── commands/
│   └── stats-wrapped.md        # Slash command for usage reports
└── skills/
    └── claude-wrapped/         # Optional: advanced skill
        ├── SKILL.md
        └── scripts/
            └── aggregate.py    # Token/usage aggregator

~/.local/bin/
├── claude-wrapped              # Telemetry wrapper (optional)
├── claude-analyze              # Analysis CLI (optional)

~/.claude/
├── telemetry.jsonl             # Session log (created by wrapper)
└── CLAUDE.md                   # Project memory
```

---

## What Gets Tracked

### Built-in (No Wrapper)
- Git branch and commits
- Modified files (via `git diff`, `git status`)
- Project structure (file count by language)
- `/stats` baseline (tokens, model, sessions)

### With Telemetry Wrapper
- Session start/end timestamps
- Duration in seconds
- Git context (repo URL, branch, commit)
- Files modified during session
- Model used (detected from output)
- Command arguments (sanitized)

### With Analysis Script
- Aggregations: tokens by project, branch, file
- Cost estimation (if model pricing provided)
- Trends: token usage over time
- Streaks: consecutive coding days
- Hotspots: most-modified files and branches

---

## Example Output

### `/stats-wrapped` (Markdown)

```
# Enhanced Stats Report

## Summary
- **Total Sessions:** 24
- **Date Range:** 2025-12-01 to 2025-12-10
- **Primary Model:** claude-3-5-sonnet-20241022
- **Estimated Tokens:** ~450K
- **Top Project:** my-ai-app
- **Top Branch:** main

## Projects

| Project | Sessions | Tokens | Top Files |
|---------|----------|--------|-----------|
| my-ai-app | 16 | 320K | agent.py, tools.py, main.py |
| research | 8 | 130K | analysis.py, utils.py |

## Branches

| Branch | Commits | Files Touched | Sessions |
|--------|---------|---------------|----------|
| main | 12 | 15 | 16 |
| feature/agent-v2 | 8 | 9 | 6 |
| dev | 3 | 4 | 2 |

## Files (Top 10)

| File | Edits | Language | Lines Changed |
|------|-------|----------|----------------|
| agent.py | 24 | Python | +480 -120 |
| tools.py | 18 | Python | +350 -80 |
| main.py | 16 | Python | +200 -50 |
| ...

## Models

| Model | Sessions | Tokens | % |
|-------|----------|--------|---|
| claude-3-5-sonnet | 20 | 400K | 88% |
| claude-3-opus | 4 | 50K | 12% |

## Sessions (Last 5)

| Timestamp | Branch | Model | Files | Tokens |
|-----------|--------|-------|-------|--------|
| 2025-12-10T18:45Z | main | sonnet | 3 | 12K |
| 2025-12-10T16:20Z | feature/agent-v2 | sonnet | 5 | 18K |
| ...
```

### `/stats-wrapped --json`

```json
{
  "report_generated_at": "2025-12-10T21:30:00Z",
  "summary": {
    "total_sessions": 24,
    "date_range": "2025-12-01 to 2025-12-10",
    "primary_model": "claude-3-5-sonnet-20241022",
    "estimated_tokens": 450000,
    "top_project": "my-ai-app",
    "top_branch": "main"
  },
  "projects": [
    {
      "name": "my-ai-app",
      "remote_url": "git@github.com:user/my-ai-app.git",
      "sessions": 16,
      "tokens": 320000,
      "top_files": ["agent.py", "tools.py", "main.py"]
    }
  ],
  ...
}
```

---

## Configuration

### Environment Variables

```bash
# Optional: Set custom telemetry log location
export CLAUDE_TELEMETRY_LOG="$HOME/.claude/telemetry.jsonl"

# Optional: Disable telemetry
export CLAUDE_TELEMETRY_DISABLED=1

# Optional: Real Claude binary path (if not in PATH)
export CLAUDE_BIN=/opt/claude/bin/claude

# Optional: Token budget (for cost estimation)
export CLAUDE_TOKEN_PRICE_SONNET=0.003  # per 1K input tokens
export CLAUDE_TOKEN_PRICE_OPUS=0.015
```

### `.claude/CLAUDE.md` Integration

Add this to your project's `CLAUDE.md` to encourage automatic telemetry runs:

```markdown
## Usage Tracking

When wrapping up a coding session, run:

\`/stats-wrapped\`

This provides insights into:
- Time spent per project/branch
- Most-edited files
- Model usage trends
- Cost breakdown

For JSON output suitable for CI/CD or dashboards:

\`/stats-wrapped --json\`
```

---

## Troubleshooting

### "stats-wrapped not found"
- Ensure `.claude/commands/` directory exists
- Verify `stats-wrapped.md` is in that directory
- Restart Claude Code REPL (`/exit` then `claude repl`)

### Telemetry not appearing
- Check `~/.claude/telemetry.jsonl` exists: `cat ~/.claude/telemetry.jsonl | jq .`
- Ensure wrapper is executable: `ls -l ~/.local/bin/claude-wrapped`
- Check alias is active: `alias claude`

### Missing git data
- Ensure you're in a git repository: `git status`
- If not in a repo, sections will gracefully skip

### Python script errors
- Ensure Python 3.8+: `python3 --version`
- Install dependencies: `pip install --user click pyyaml pandas`

---

## Advanced: Custom MCP Integration (Future)

You can connect Claude Code to an MCP server that exposes your telemetry data:

```bash
# In ~/.claude/settings.json
{
  "mcp_servers": {
    "telemetry": {
      "command": "python",
      "args": ["~/.local/bin/claude-mcp-telemetry.py"]
    }
  }
}
```

Then use:
```
> /mcp__telemetry__report branch:main days:7
```

---

## Privacy & Storage

- **Local-only:** Telemetry is stored in `~/.claude/` (not uploaded)
- **Git-safe:** Telemetry log not tracked in repositories (add to `.gitignore`)
- **Session logs:** Only contain file paths, branch names, and timestamps—no code content
- **Optional:** Set `CLAUDE_TELEMETRY_DISABLED=1` to opt out

---

## Contributing & Feedback

Found a bug or have a suggestion? Create an issue or PR with:
- Your OS and Claude version (`claude --version`)
- Sample telemetry entries (scrubbed of sensitive paths)
- Expected vs. actual output

---

## License

Same as Claude Code. Free to use and modify.

---

## FAQ

**Q: Can I use this across multiple projects?**
A: Yes. The telemetry wrapper logs across all projects. Use `--project` flag to filter.

**Q: Does this track what I code?**
A: No. Only file paths, branches, timestamps, and token counts. No code content is logged.

**Q: Can I export this data?**
A: Yes. Use `/stats-wrapped --json > my-stats.json` or `claude-analyze --json`.

**Q: What about token costs?**
A: The analyzer can estimate costs if you set environment variables. See "Configuration" above.

**Q: Is there a web dashboard?**
A: Not yet. The JSON output can feed into Grafana, Datadog, or a custom dashboard.

**Q: Can I reset my telemetry?**
A: Yes: `rm ~/.claude/telemetry.jsonl` (starts fresh from next session)