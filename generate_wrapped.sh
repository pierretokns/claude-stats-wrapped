#!/bin/bash

# Claude Code Wrapped Generator
# Run this script to generate your personalized Claude Code Wrapped report

set -e

# Get current year dynamically
YEAR=$(date +%Y)

echo "🎯 Claude Code Wrapped $YEAR Generator"
echo "======================================"
echo

# Check if Python 3 is available
if ! command -v python3 &> /dev/null; then
    echo "❌ Error: Python 3 is required but not installed"
    echo "Please install Python 3 and try again"
    exit 1
fi

# Get script directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ANALYZER="$SCRIPT_DIR/claude_wrapped_analyzer.py"

# Check if analyzer exists
if [ ! -f "$ANALYZER" ]; then
    echo "❌ Error: Analyzer script not found at $ANALYZER"
    exit 1
fi

# Check for optional dependencies
echo "📦 Checking for optional dependencies..."
if python3 -c "import matplotlib, seaborn" 2>/dev/null; then
    echo "✅ Enhanced charts available (matplotlib & seaborn installed)"
else
    echo "ℹ️  Install matplotlib & seaborn for enhanced charts:"
    echo "   pip3 install matplotlib seaborn"
fi

echo

# Run the analyzer and capture output
echo "🚀 Analyzing your Claude Code history..."
python3 "$ANALYZER" "$@" 2>&1 | tee /tmp/claude_wrapped_output.log

# Extract the output file from the log
OUTPUT_FILE=$(grep "Generated interactive report:" /tmp/claude_wrapped_output.log | tail -1 | awk '{print $NF}')

echo
echo "✨ Done! Your Claude Code Wrapped $YEAR is ready!"
echo
echo "🚀 Opening report in your default browser..."
echo "💡 Tips:"
echo "   • Use arrow keys or spacebar to navigate slides"
echo "   • Hover over charts for detailed insights"
echo "   • Share your results with the share button"
echo "   • Check out your developer personality type!"

# Auto-open the report
if [ -f "$OUTPUT_FILE" ]; then
    echo "📂 Opening: $OUTPUT_FILE"
    open "$OUTPUT_FILE" 2>/dev/null || xdg-open "$OUTPUT_FILE" 2>/dev/null || echo "Please open $OUTPUT_FILE manually"
else
    echo "⚠️  Could not find output file, looking for claude_wrapped_$YEAR.html"
    if [ -f "claude_wrapped_$YEAR.html" ]; then
        open claude_wrapped_$YEAR.html 2>/dev/null || xdg-open claude_wrapped_$YEAR.html 2>/dev/null || echo "Please open claude_wrapped_$YEAR.html manually"
    else
        echo "❌ No report found. Please check the output above."
    fi
fi

# Clean up
rm -f /tmp/claude_wrapped_output.log