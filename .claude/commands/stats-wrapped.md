---
allowed-tools: Bash(git *), Bash(find *), Bash(jq *), Bash(cat *), Bash(python3 *)
argument-hint: [--json] [--last N days] [--wrapped]
description: Deep-dive stats on Claude usage by project, branch, and file
---

# Enhanced Stats Wrapped

Analyze your Claude Code usage with granular detail: per-project metrics, per-branch breakdown, file-level interactions, session history with git context, and performance trends.

**NEW: --wrapped flag generates an interactive, shareable Claude Code Wrapped report inspired by Spotify Wrapped!**

## Task

Check if the `--wrapped` flag is provided. If so:

1. Run the Python analyzer to generate an interactive Claude Code Wrapped report:
!`python3 ./claude_wrapped_analyzer.py --output claude_wrapped_$(date +%Y).html --json`

2. Report back with:
   - A summary of key insights
   - Link to the generated HTML report
   - Instructions for viewing and sharing

Otherwise (standard report mode), generate a comprehensive usage report by:

1. **Collecting current metrics** from the built-in `/stats` command baseline
2. **Gathering git context** to correlate usage with branches and projects
3. **Analyzing activity history** across sessions and files touched
4. **Computing aggregations** by project, branch, and file path
5. **Rendering a formatted report** showing tokens, sessions, models, and trends

Execute the following bash commands to gather data, then synthesize the results into a clear, actionable report.

## Data Collection

### Session and Usage Baseline
!`claude code session info 2>/dev/null || echo "Session metadata not directly accessible"`

### Git Repository Context
!`git config --get remote.origin.url 2>/dev/null || echo "No git remote"`
!`git rev-parse --show-toplevel 2>/dev/null || echo "Not in git repo"`
!`git branch -a 2>/dev/null | head -20 || echo "No git branches"`
!`git branch --show-current 2>/dev/null || echo "No current branch"`

### Recent Commits with Timestamps
!`git log --oneline --graph --all -20 2>/dev/null || echo "No git history"`

### Modified Files in Recent Sessions
!`git status --short 2>/dev/null || echo "No staged changes"`
!`git diff --name-only HEAD~5..HEAD 2>/dev/null | head -20 || echo "No recent diffs"`

### Project Structure
!`find . -type f -name "*.json" -o -name "*.ts" -o -name "*.js" -o -name "*.py" 2>/dev/null | head -30 || echo "No source files found"`

### Token Usage from Last Session
!`cat ~/.claude/session_log.json 2>/dev/null | jq '.sessions[-5:]' || echo "No session log available"`

### File Interaction Patterns
!`find . -name ".claude" -type d 2>/dev/null && echo "Claude.md exists" || echo "No .claude config"`
!`cat CLAUDE.md 2>/dev/null | head -5 || echo "No CLAUDE.md"`

## Report Generation

Based on the collected data above, generate a comprehensive usage report with the following structure:

### 1. **Executive Summary**
   - Total sessions analyzed
   - Date range covered
   - Primary model used
   - Estimated token consumption
   - Top project and branch

### 2. **Project Breakdown**
   For each active project/repo:
   - Remote URL or local path
   - Number of branches active
   - Sessions in this project
   - Estimated tokens spent
   - Most modified files

### 3. **Branch Analysis**
   For each active branch:
   - Branch name
   - Last commit hash + message
   - Files touched since branch point
   - Sessions on this branch
   - Session dates/times

### 4. **File-Level Telemetry**
   Top 10 most-modified files:
   - File path
   - Number of edits (approx from git diff)
   - Languages detected
   - Estimated lines changed

### 5. **Model & Cost Insights**
   - Model distribution (e.g., Sonnet 4.5 vs Opus)
   - Approximate token spend by model
   - Cost estimation (if available)
   - Tokens/session trend

### 6. **Session Timeline**
   - Last 10 sessions: timestamp, duration, branch, files touched, model used
   - Streaks (days with multiple sessions)
   - Peak activity times

### 7. **Recommendations**
   - High-usage files that could benefit from refactoring
   - Branches with stale commits
   - Optimization opportunities

## Output Format

Present the report in a clean, readable format. If the user passed `--json`, output as JSON with the following schema:

```json
{
  "report_generated_at": "ISO8601",
  "summary": {
    "total_sessions": 0,
    "date_range": "YYYY-MM-DD to YYYY-MM-DD",
    "primary_model": "string",
    "estimated_tokens": 0,
    "top_project": "string",
    "top_branch": "string"
  },
  "projects": [
    {
      "name": "string",
      "remote_url": "string",
      "sessions": 0,
      "tokens": 0,
      "top_files": ["string"]
    }
  ],
  "branches": [
    {
      "name": "string",
      "last_commit": "string",
      "files_touched": ["string"],
      "sessions": 0
    }
  ],
  "files": [
    {
      "path": "string",
      "edits": 0,
      "language": "string",
      "lines_changed": 0
    }
  ],
  "models": {
    "model_name": {
      "sessions": 0,
      "tokens": 0,
      "percentage": 0.0
    }
  },
  "sessions": [
    {
      "timestamp": "ISO8601",
      "branch": "string",
      "model": "string",
      "files": ["string"],
      "tokens": 0
    }
  ]
}
```

Otherwise, render as a formatted Markdown report with headers, tables, and bullet points for easy reading in the terminal.

## Notes

- If git data is unavailable, gracefully skip git-based sections
- Session logs may not be directly exposed; use git diff as a proxy for activity
- Approximate token counts based on available API metrics or session logs
- This report is cumulative across all projects in the working directory and globally configured projects
- If `--last N days` is provided, filter to only include sessions and commits from the past N days

## Success Criteria

✅ Report includes at least 3 of: projects, branches, files, models, sessions
✅ Timestamps are ISO8601 formatted
✅ JSON output is valid and parseable
✅ Markdown output is terminal-friendly and readable
✅ No errors on missing data; sections degrade gracefully