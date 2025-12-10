# Claude Code Wrapped 2025 🎯

Your personalized year-in-review for AI-assisted development, inspired by Spotify Wrapped's viral success!

## ✨ NEW: Interactive Charts! 🎨

- **Fully Interactive**: Hover, zoom, and pan through your data
- **Beautiful Visualizations**: Professional charts powered by Plotly
- **Real Insights**: Understand your coding patterns deeply
- **Dark Theme**: Matches Spotify Wrapped aesthetic

## ✨ Features

### 🎭 Developer Personality
- **The AI Pioneer**: For ML/AI enthusiasts pushing boundaries
- **The Cloud Architect**: For distributed systems builders
- **The Polyglot Explorer**: For multi-language adventurers
- **The Quality Guardian**: For testing champions
- **The Collaboration Master**: For git workflow wizards
- **The Full Stack Creator**: For versatile developers

### 🏙️ Coding City Match
Like Spotify's "Sound Town," get matched with a tech city that matches your coding style!

### 📊 Interactive Visuals
- Animated slides with smooth transitions
- Beautiful gradient designs inspired by Spotify
- Progress bars and statistics that come to life
- Mobile-optimized for sharing on social media

### 🔍 Deep Analytics
- Total sessions and coding streaks
- Peak productivity hours
- Token usage estimates
- Top projects by engagement
- Topic detection (AI/ML, Docker, Git, etc.)

## 🚀 Quick Start

### Option 1: Using the Slash Command
```bash
/stats-wrapped --wrapped
```

### Option 2: Direct Python Script
```bash
# Generate your wrapped report
python3 claude_wrapped_analyzer.py

# Or with custom output file
python3 claude_wrapped_analyzer.py --output my_wrapped_2024.html

# Include JSON data for further analysis
python3 claude_wrapped_analyzer.py --json
```

### Option 3: Using the Wrapper Script
```bash
# Run the interactive generator
./generate_wrapped.sh
```

## 📱 Viewing Your Report

1. Open the generated HTML file in your browser
2. Navigate slides with:
   - Arrow keys (↑↓)
   - Spacebar (forward)
   - Mouse wheel/scroll
3. Use the share button to post results
4. Download as PDF for keepsake

## 📊 Example Insights

```
🎯 Claude Code Wrapped 2024:
📈 Total Sessions: 603
🔥 Active Days: 21
⚡ Avg Sessions/Day: 28.7
🏙️ Your Coding City: Austin, TX
🎭 Developer Personality: The Polyglot Explorer
⏰ Power Hour: 15:00
📊 Tokens Generated: 74,715
```

## 🎨 What Makes It Viral?

Based on research into Spotify Wrapped's success factors:

1. **Identity Expression** - Showcase your developer personality
2. **Social Comparison** - Compare stats with peers
3. **Personalized Storytelling** - Your unique coding journey
4. **Beautiful Visuals** - Shareable, professional design
5. **Gamification** - Unlock insights progressively
6. **Mobile Optimization** - Perfect for social sharing

## 📁 File Structure

```
claude-stats-wrapped/
├── claude_wrapped_analyzer.py  # Main analysis script
├── generate_wrapped.sh         # Interactive wrapper
├── README.md                   # This file
├── claude_wrapped_2024.html    # Generated report
├── claude_wrapped_2024.json    # Optional JSON data
└── .claude/
    └── commands/
        └── stats-wrapped.md     # Slash command definition
```

## 🔧 Customization

### Adding New Personalality Types
Edit `determine_developer_personality()` in `claude_wrapped_analyzer.py`:

```python
def determine_developer_personality(self):
    # Add your logic here
    return "Your New Personality Type"
```

### Custom Colors
Modify the `COLORS` dictionary at the top of the script:

```python
COLORS = {
    'primary': '#YOUR_COLOR',
    'secondary': '#YOUR_COLOR',
    # ... etc
}
```

### New Cities
Update `match_coding_city()` to add more matching logic.

## 📈 Advanced Usage

### Token Estimation
The script estimates tokens using a 4:1 character-to-token ratio, which is a standard approximation for English text.

### Topic Detection
Automatically detects coding topics from session content:
- Python, JavaScript, TypeScript
- Docker, Kubernetes
- Git workflows
- AI/ML frameworks
- Testing frameworks
- Database queries

### Temporal Analysis
- Tracks activity by hour of day
- Identifies coding streaks
- Shows productivity patterns

## 🚀 Share Your Wrapped!

When you share your Claude Code Wrapped 2024, use:
- #ClaudeCodeWrapped
- #DeveloperWrapped
- #AIWrapped
- #CodingYearInReview

## 🤝 Contributing

Have ideas for making it more viral? Consider:
- More personality types
- Additional visualizations
- Social features (comparing with friends)
- Integration with GitHub/GitLab
- More detailed analytics

## 📄 License

This project is open source - feel free to adapt and improve!

---

**Generated with ❤️ by Claude Code**
*Your AI coding companion for 2024*