# Claude Code Stats Wrapped — Quick Reference

## Installation (5 minutes)

### Minimum Setup (Slash Command Only)
```bash
mkdir -p .claude/commands
cp stats-wrapped.md .claude/commands/
# Restart Claude Code REPL and you're done!
```

### Full Setup (With Persistent Telemetry)
```bash
# 1. Install wrapper
mkdir -p ~/.local/bin
cp claude-tel-wrap.sh ~/.local/bin/claude-wrapped
chmod +x ~/.local/bin/claude-wrapped

# 2. Add to ~/.bashrc or ~/.zshrc
alias claude='~/.local/bin/claude-wrapped'
source ~/.bashrc

# 3. Install analyzer
cp analyze-telemetry.py ~/.local/bin/claude-analyze
chmod +x ~/.local/bin/claude-analyze

# 4. Install Python deps (one-time)
pip install --user click pyyaml pandas
```

---

## Usage

### In Claude Code REPL

```bash
# Basic report (Markdown)
> /stats-wrapped

# JSON output for parsing/integration
> /stats-wrapped --json

# Last 7 days only
> /stats-wrapped --last 7

# Last 30 days (Markdown table format)
> /stats-wrapped --last 30
```

### Command Line (With Full Setup)

```bash
# Full report
claude-analyze --report

# JSON output
claude-analyze --json

# By branch
claude-analyze --branch main
claude-analyze --branch feature/new-agent

# By project
claude-analyze --project my-ai-app
claude-analyze --project research

# Time range
claude-analyze --days 7
claude-analyze --days 30

# Combined filters
claude-analyze --branch dev --project my-ai-app --days 7 --json
```

---

## What You Get

### Markdown Report includes:
- ✅ Total sessions & date range
- ✅ Sessions grouped by **project**
- ✅ Sessions grouped by **branch**
- ✅ Top 15 **most-edited files**
- ✅ **Model distribution** (Sonnet vs Opus, etc.)
- ✅ Session history with **timestamps**
- ✅ Recommendations for optimization

### JSON Report includes:
```json
{
  "report_generated_at": "ISO8601",
  "summary": { /* tokens, models, top project/branch */ },
  "projects": { /* per-project metrics */ },
  "branches": { /* per-branch metrics */ },
  "files": { /* file touch counts */ },
  "models": { /* model distribution */ }
}
```

---

## Data Sources

### Without Wrapper (Fast, Git-based)
- Current git repository context
- Recent commits and branches
- Modified/staged files
- Project structure (file counts)
- Estimated tokens from `/stats`

**Pros:** Zero setup, instant
**Cons:** No cross-session tracking

### With Wrapper (Comprehensive)
- All of the above, PLUS:
- Session start/end times & duration
- Files touched per session
- Model used per session
- Command history (sanitized)
- Cross-project aggregations

**Logs to:** `~/.claude/telemetry.jsonl` (JSONL format, one session per line)

---

## Example Output

### `/stats-wrapped` (Markdown)

```
# Enhanced Stats Report

## Summary
- **Total Sessions:** 24
- **Date Range:** 2025-12-01 to 2025-12-10
- **Primary Model:** claude-3-5-sonnet-20241022

## Projects
| Project | Sessions | Duration | Branches | Top Files |
|---------|----------|----------|----------|-----------|
| my-ai-app | 16 | 14h 32m | 3 | agent.py, tools.py, main.py |
| research | 8 | 6h 45m | 2 | analysis.py, utils.py |

## Branches
| Branch | Sessions | Duration | Files | Last Commit |
|--------|----------|----------|-------|-------------|
| main | 16 | 14h 32m | 15 | `a1b2c3d` |
| feature/agent-v2 | 6 | 5h 20m | 9 | `e4f5g6h` |

## Most-Touched Files (Top 15)
1. agent.py — 24 touches
2. tools.py — 18 touches
3. main.py — 16 touches
...

## Model Usage
| Model | Sessions | % |
|-------|----------|---|
| claude-3-5-sonnet | 20 | 83% |
| claude-3-opus | 4 | 17% |
```

### `claude-analyze --json` (sample)

```json
{
  "report_generated_at": "2025-12-10T21:30:00Z",
  "summary": {
    "total_sessions": 24,
    "date_range": "2025-12-01 to 2025-12-10",
    "total_duration_seconds": 52320,
    "primary_model": "claude-3-5-sonnet-20241022",
    "top_project": "my-ai-app",
    "top_branch": "main"
  },
  "projects": {
    "my-ai-app": {
      "sessions": 16,
      "total_duration_seconds": 52320,
      "branches": ["main", "feature/agent-v2"],
      "top_files": ["agent.py", "tools.py", "main.py"]
    }
  },
  "models": {
    "claude-3-5-sonnet-20241022": 20,
    "claude-3-opus-20250219": 4
  }
}
```

---

## Troubleshooting

| Issue | Fix |
|-------|-----|
| `/stats-wrapped: command not found` | Ensure `.claude/commands/stats-wrapped.md` exists, restart REPL |
| `No telemetry data available` | Install wrapper or ensure `.claude/` directory exists |
| Python script errors | `pip install --user click pyyaml pandas` |
| Git context missing | Run in a git repo; gracefully degrades if not available |
| Permission denied: `claude-wrapped` | `chmod +x ~/.local/bin/claude-wrapped` |

---

## Environment Variables

```bash
# Optional: Custom telemetry location
export CLAUDE_TELEMETRY_LOG="$HOME/.claude/telemetry.jsonl"

# Optional: Disable telemetry collection
export CLAUDE_TELEMETRY_DISABLED=1

# Optional: Real Claude binary (if not in PATH)
export CLAUDE_BIN=$(which claude)
```

---

## File Structure (After Setup)

```
.claude/
├── commands/
│   └── stats-wrapped.md              # Main slash command
└── telemetry.jsonl                   # (created by wrapper)

~/.local/bin/
├── claude-wrapped                    # Wrapper script
└── claude-analyze                    # Analysis CLI

~/.claude/
├── CLAUDE.md                         # Project memory
└── telemetry.jsonl                   # Session logs (JSONL)
```

---

## Privacy & Security

✅ **Local-only:** No data leaves your machine
✅ **No code tracked:** Only file paths, branches, timestamps
✅ **Optional:** Disable with `CLAUDE_TELEMETRY_DISABLED=1`
✅ **Git-safe:** Add `~/.claude/telemetry.jsonl` to `.gitignore`

---

## Real-World Examples

### Track time per project
```bash
claude-analyze --json | jq '.projects | to_entries | map({name: .key, hours: (.value.total_duration_seconds / 3600 | round)})'
```

### Find most-touched files in last week
```bash
claude-analyze --days 7 --json | jq '.files | keys[] | select(. | contains("py")) | .'
```

### Export to CSV
```bash
claude-analyze --json | jq -r '.projects | to_entries | .[] | [.key, .value.sessions, .value.total_duration_seconds] | @csv'
```

### Check model spending (estimate)
```bash
# Sonnet: ~$0.003 per 1K tokens, Opus: ~$0.015
# Customize with: CLAUDE_TOKEN_PRICE_SONNET=0.003 claude-analyze --json
```

---

## Next Steps

1. ✅ Install slash command (or full setup)
2. ✅ Run `/stats-wrapped` or `claude-analyze` to see your metrics
3. ✅ Bookmark this guide for quick reference
4. ✅ Set up CI/CD integration (export JSON to S3, Datadog, etc.)
5. ✅ (Optional) Build a custom dashboard on top of the JSON output

---

## Support & Feedback

- 🐛 Bug? Check the telemetry log: `tail -20 ~/.claude/telemetry.jsonl`
- 💡 Feature request? Open an issue or submit a PR
- 📊 Data privacy concern? All processing is local; never uploaded

---

**Generated:** Claude Code Stats Wrapped v1.0
**License:** Same as Claude Code
**Last Updated:** 2025-12-10