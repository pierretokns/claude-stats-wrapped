# Claude Code Wrapped - Setup Guide

## Quick Start

### 1. Install Dependencies

#### Option A: Using pip (Recommended)
```bash
# Install required packages
pip install matplotlib seaborn pandas numpy

# Or install with the pyproject.toml
pip install -e .
```

#### Option B: Using a Virtual Environment
```bash
# Create and activate a virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install matplotlib seaborn pandas numpy
```

### 2. Run the Report

#### Direct Python Execution
```bash
python3 claude_wrapped_analyzer.py --output my_wrapped_2025.html --json
```

#### Using the Bash Script
```bash
./generate_wrapped.sh --output my_wrapped_2025.html --json
```

#### Using the Slash Command
```
/stats-wrapped --wrapped
```

## Features

### ✅ **Fixed Issues**
- **Project Names**: Now properly decode project paths (e.g., `-Users-pierre-sundai-project` → `sundai/project`)
- **Session Count**: Fixed inflation - now counts unique sessions (151 instead of 55,000)
- **Interactive Charts**: Added 4 new chart slides:
  - Project usage bar chart
  - Daily activity timeline
  - Hourly activity heatmap
  - Token breakdown donut chart

### 📊 **Data Sources**
- **Primary**: `~/.claude/projects/*/*.jsonl` - Real session data with accurate tokens
- **Fallback**: `~/.claude/history.jsonl` - Legacy format with estimates

### 📈 **Report Sections**
1. Title slide with dynamic year
2. Total sessions overview
3. Developer personality type
4. Your coding soulmate city
5. **NEW**: Project usage chart
6. **NEW**: Daily activity chart
7. **NEW**: Hourly heatmap
8. **NEW**: Token breakdown chart
9. Power stats summary

## Troubleshooting

### Charts Not Showing?
Install the required packages:
```bash
pip install matplotlib seaborn pandas numpy
```

### Token Counts Are Zero?
The analyzer extracts tokens from Claude's actual usage data. If you're seeing zeros, it might be because:
- Your sessions only contain assistant messages (no input tokens)
- The usage data is stored in a different format

### Project Names Still Truncated?
Check the project path decoding logic in `claude_wrapped_analyzer.py` around line 109-118.

## Advanced Usage

### Custom Output Directory
```bash
python3 claude_wrapped_analyzer.py --output /path/to/report.html
```

### Export to JSON
```bash
python3 claude_wrapped_analyzer.py --json --output report.html
# This creates both report.html and report.json
```

### Analyzing Specific Date Range
You can modify the `get_daily_activity` method in `claude_data_extractor.py` to filter by date range.

## Architecture

```
.claude/
├── commands/
│   └── stats-wrapped.md      # Slash command definition
├── utils/
│   ├── date_helper.py        # Date utilities
│   ├── claude_data_extractor.py  # Data extraction from ~/.claude
│   └── chart_generator.py    # Chart generation utilities
└── README.md                 # Implementation docs

Root directory:
├── claude_wrapped_analyzer.py # Main analyzer script
├── generate_wrapped.sh       # Bash wrapper script
├── pyproject.toml           # Python project configuration
└── SETUP.md                  # This file
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

MIT License - feel free to use and modify as needed!