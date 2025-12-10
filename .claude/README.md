# Claude Code Wrapped - Implementation Details

## Overview
This is a **Slash Command** implementation for generating personalized Claude Code usage reports, inspired by Spotify Wrapped.

### Enhanced Data Collection

The analyzer now extracts comprehensive data from multiple sources in `~/.claude`:

1. **Primary Source**: `~/.claude/projects/[project-name]/*.jsonl`
   - Contains actual session data with precise token counts
   - Includes input, output, and cache token breakdown
   - Tracks models used, languages, and agent IDs
   - 55,000+ sessions with 93M+ tokens (real data)

2. **Fallback Source**: `~/.claude/history.jsonl`
   - Legacy format with basic session information
   - Uses estimation algorithms for token counts
   - Limited metadata compared to project data

## Architecture Decision: Slash Command vs Skill

### Why Slash Command?
- ✅ **Single Action**: Generate report once without persistent state
- ✅ **Simple Interface**: Easy discovery with `/stats-wrapped --wrapped`
- ✅ **No Configuration**: Works out of the box without setup
- ✅ **Direct Execution**: Immediate results without complex workflows

### When to Use a Skill Instead:
- Multi-step interactive processes
- Tools requiring user preferences/settings
- Complex workflows with state management
- Features needing persistent storage

## File Organization

```
.claude/
├── commands/
│   └── stats-wrapped.md      # Slash command definition
├── utils/
│   └── date_helper.py        # Shared date utilities
└── README.md                 # This documentation

Root directory:
├── claude_wrapped_analyzer.py # Main Python analyzer
├── generate_wrapped.sh       # Bash wrapper script
└── README.md                 # Project documentation
```

## Best Practices Implemented

### 1. Dynamic Date Handling
- Uses current year automatically (no hardcoded dates)
-Reusable date utilities in `.claude/utils/`
- Future-proof implementation

### 2. Token Calculation
- Sophisticated estimation based on content analysis
- Considers code density patterns
- Estimates both input and response tokens

### 3. Error Handling
- Graceful degradation for missing dependencies
- Clear error messages and fallbacks

### 4. Output Formats
- Interactive HTML report for sharing
- JSON output for further analysis
- Terminal-friendly summary

## Usage

### Direct Python Execution
```bash
python3 claude_wrapped_analyzer.py --output claude_wrapped_2025.html --json
```

### Bash Wrapper
```bash
./generate_wrapped.sh --output my_report.html --json
```

### Slash Command
```
/stats-wrapped --wrapped
```

## Future Enhancements

### Potential Skill Implementation
If expanding to:
- Compare year-over-year statistics
- Interactive data exploration
- User preference storage
- Team-based analytics

### Additional Features
- Export to PDF
- Embed in other platforms
- Real-time updates
- Custom themes