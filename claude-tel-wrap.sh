#!/usr/bin/env bash
# claude-telemetry-wrapper.sh
# 
# Wrap Claude Code invocations to capture telemetry:
# - Current git branch, repo, file context
# - Session start/end times
# - Tokens used (via /cost)
# - Files touched
#
# Installation:
#   1. Copy to ~/.local/bin/claude-wrapped
#   2. chmod +x ~/.local/bin/claude-wrapped
#   3. Alias: alias claude='claude-wrapped'
#   4. Logs go to: ~/.claude/telemetry.jsonl

set -e

TELEMETRY_LOG="${HOME}/.claude/telemetry.jsonl"
TEMP_SESSION="/tmp/claude_session_$$.json"

# Ensure telemetry dir exists
mkdir -p "$(dirname "$TELEMETRY_LOG")"

# Capture session context
SESSION_START=$(date -u +%s)
SESSION_START_ISO=$(date -u +%Y-%m-%dT%H:%M:%SZ)

# Git context
REPO_URL=$(git config --get remote.origin.url 2>/dev/null || echo "unknown")
REPO_PATH=$(git rev-parse --show-toplevel 2>/dev/null || echo "unknown")
BRANCH=$(git branch --show-current 2>/dev/null || echo "unknown")
COMMIT=$(git rev-parse HEAD 2>/dev/null | cut -c1-7 || echo "unknown")

# Get the active files (staged or modified)
FILES_MODIFIED=$(git diff --name-only --cached --others --exclude-standard 2>/dev/null | head -20 | jq -R . | jq -s . || echo "[]")

# Call the real Claude Code
SESSION_OUTPUT=$("${CLAUDE_BIN:-claude}" "$@" 2>&1 || true)

SESSION_END=$(date -u +%s)
SESSION_END_ISO=$(date -u +%Y-%m-%dT%H:%M:%SZ)
SESSION_DURATION=$((SESSION_END - SESSION_START))

# Try to extract model and tokens from output
# (Claude Code doesn't expose this easily; best effort)
MODEL=$(echo "$SESSION_OUTPUT" | grep -o "claude-[^ ]*" | head -1 || echo "unknown")

# Log telemetry entry
cat >> "$TELEMETRY_LOG" << EOF
{
  "timestamp": "$SESSION_START_ISO",
  "end_time": "$SESSION_END_ISO",
  "duration_seconds": $SESSION_DURATION,
  "repo_url": "$REPO_URL",
  "repo_path": "$REPO_PATH",
  "branch": "$BRANCH",
  "commit": "$COMMIT",
  "model": "$MODEL",
  "files_modified": $FILES_MODIFIED,
  "command": [$(printf '%s\n' "$@" | jq -R . | paste -sd, -)],
  "session_id": "$$"
}
EOF

# Output the session log
echo "$SESSION_OUTPUT"

# Summary footer (optional)
cat << EOF >&2

[Claude Telemetry] Session logged
  Branch: $BRANCH | Files: $(echo "$FILES_MODIFIED" | jq 'length') | Duration: ${SESSION_DURATION}s
  Log: $TELEMETRY_LOG
EOF
