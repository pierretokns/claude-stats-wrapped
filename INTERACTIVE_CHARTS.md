# Claude Code Wrapped - Interactive Charts

## Overview

The report now features **fully interactive charts** powered by Plotly, replacing the static matplotlib images with dynamic, zoomable, and hover-enabled visualizations.

## 🎯 Interactive Features

### 1. **Project Usage Chart**
- **Horizontal bar chart** showing your top 15 projects by token usage
- **Hover interactions**: See exact token counts, session numbers, and averages
- **Color-coded**: Uses Spotify's signature green
- **Responsive**: Adjusts to number of projects

### 2. **Activity Timeline**
- **Multi-layer visualization**:
  - Bar chart: Daily session counts
  - Line chart: 7-day rolling average
  - Area chart: Cumulative sessions over time
- **Interactive tooltips**: Hover for exact dates and counts
- **Zoom and pan**: Explore specific time periods

### 3. **Token Analysis**
- **Stacked bar chart**: Input vs Output tokens per project
- **Project categorization**: Automatic classification (AI/ML, Web Dev, Testing, etc.)
- **Hover details**: Exact token breakdowns per project

### 4. **Coding Efficiency**
- **Scatter plot**: Sessions vs Tokens per Session
- **Color-coded by project type**: Visual patterns in coding behavior
- **Logarithmic scale**: Better visualization of varied project sizes
- **Insights**: Identify your most efficient coding patterns

## 🛠 Technical Implementation

### Dependencies
```bash
pip install plotly pandas numpy
```

### Chart Generation Process
1. **Data Extraction**: Pulls from `~/.claude/projects/*/*.jsonl`
2. **Analysis**: Calculates metrics, aggregates data
3. **Visualization**: Creates Plotly figures with custom styling
4. **Embedding**: Injects as HTML with CDN-hosted Plotly.js

### Custom Styling
- **Dark theme**: Matches Spotify Wrapped aesthetic
- **Brand colors**: Spotify green (#1DB954) and complementary palette
- **Responsive design**: Works on all screen sizes
- **Accessibility**: High contrast, clear labels

## 📊 Data Insights

The interactive charts reveal:

- **Peak productivity**: Identify your most active periods
- **Project focus**: See where you spend most tokens/sessions
- **Efficiency patterns**: Find your optimal workflow
- **Trend analysis**: Track improvement over time
- **Cost optimization**: Understand token usage patterns

## 🎮 Using the Charts

### Navigation
- **Arrow keys/Space**: Navigate between slides
- **Mouse hover**: Reveal detailed information
- **Click & drag**: Zoom into specific areas
- **Reset**: Double-click to reset zoom

### Tips
1. **Hover over bars** for exact numbers
2. **Zoom in** on timeline to see daily patterns
3. **Compare** projects using the legend toggles
4. **Export** charts using Plotly's camera tool

## 🔧 Troubleshooting

### Charts Not Loading?
- Check console for JavaScript errors
- Ensure internet connection for Plotly CDN
- Try refreshing the page

### Data Missing?
- Verify `~/.claude/projects/` exists
- Check file permissions
- Run with `--json` flag to debug data extraction

### Performance Issues?
- Large datasets may load slowly
- Consider filtering by date range
- Close unused browser tabs

## Future Enhancements

- **Real-time updates**: Live data streaming
- **Comparative analysis**: Year-over-year comparisons
- **Team analytics**: Multi-user reports
- **Custom metrics**: User-defined KPIs
- **Export options**: PDF, PNG, data downloads