#!/usr/bin/env python3
"""
Chart generation utilities for Claude Code Wrapped reports
"""

import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import seaborn as sns
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from pathlib import Path
import base64
import io

# Set style
plt.style.use('dark_background')
sns.set_palette("husl")

class ChartGenerator:
    """Generate interactive charts for Claude Code Wrapped report"""

    def __init__(self):
        self.colors = {
            'primary': '#1DB954',  # Spotify green
            'secondary': '#191414',  # Spotify black
            'accent': '#1ED760',    # Bright green
            'purple': '#9B59B6',
            'blue': '#3498DB',
            'orange': '#E67E22',
            'pink': '#E91E63',
            'teal': '#1ABC9C',
            'yellow': '#F1C40F'
        }

    def generate_project_chart(self, projects_data: dict, output_dir: str = ".") -> str:
        """Generate a horizontal bar chart of top projects by token usage"""
        # Sort projects by total tokens and take top 10
        sorted_projects = sorted(
            projects_data.items(),
            key=lambda x: x[1].get('total_tokens', 0),
            reverse=True
        )[:10]

        if not sorted_projects:
            return ""

        fig, ax = plt.subplots(figsize=(12, 8))
        fig.patch.set_facecolor('#1a1a1a')
        ax.set_facecolor('#2a2a2a')

        # Prepare data
        project_names = [p[0][:30] + '...' if len(p[0]) > 30 else p[0] for p in sorted_projects]
        token_counts = [p[1].get('total_tokens', 0) for p in sorted_projects]

        # Create horizontal bar chart
        bars = ax.barh(range(len(project_names)), token_counts, color=self.colors['primary'])

        # Customize
        ax.set_yticks(range(len(project_names)))
        ax.set_yticklabels(project_names, fontsize=12)
        ax.set_xlabel('Tokens', fontsize=14, fontweight='bold')
        ax.set_title('Top Projects by Token Usage', fontsize=18, fontweight='bold', pad=20)

        # Add value labels on bars
        for i, bar in enumerate(bars):
            width = bar.get_width()
            ax.text(width + max(token_counts) * 0.01, bar.get_y() + bar.get_height()/2,
                   f'{width:,}', ha='left', va='center', fontweight='bold')

        # Remove top and right spines
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)

        plt.tight_layout()

        # Save as base64 for embedding in HTML
        buffer = io.BytesIO()
        plt.savefig(buffer, format='png', dpi=150, bbox_inches='tight', facecolor='#1a1a1a')
        buffer.seek(0)
        image_base64 = base64.b64encode(buffer.getvalue()).decode()
        plt.close()

        return f"data:image/png;base64,{image_base64}"

    def generate_daily_activity_chart(self, daily_activity: dict, output_dir: str = ".") -> str:
        """Generate a line chart of daily activity"""
        if not daily_activity:
            return ""

        # Convert to DataFrame
        dates = list(daily_activity.keys())
        counts = list(daily_activity.values())

        # Create date range with missing days as 0
        start_date = min(dates)
        end_date = max(dates)
        date_range = pd.date_range(start=start_date, end=end_date, freq='D')

        # Fill missing dates with 0
        full_counts = [daily_activity.get(str(d.date()), 0) for d in date_range]

        fig, ax = plt.subplots(figsize=(14, 6))
        fig.patch.set_facecolor('#1a1a1a')
        ax.set_facecolor('#2a2a2a')

        # Create line chart with area fill
        ax.plot(date_range, full_counts, color=self.colors['accent'], linewidth=3)
        ax.fill_between(date_range, full_counts, alpha=0.3, color=self.colors['accent'])

        # Customize
        ax.set_xlabel('Date', fontsize=14, fontweight='bold')
        ax.set_ylabel('Sessions', fontsize=14, fontweight='bold')
        ax.set_title('Daily Activity Over Time', fontsize=18, fontweight='bold', pad=20)

        # Format x-axis
        ax.xaxis.set_major_formatter(mdates.DateFormatter('%b %d'))
        ax.xaxis.set_major_locator(mdates.WeekdayLocator(interval=1))
        plt.xticks(rotation=45)

        # Add grid
        ax.grid(True, alpha=0.2, linestyle='--')

        # Remove top and right spines
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)

        plt.tight_layout()

        # Save as base64
        buffer = io.BytesIO()
        plt.savefig(buffer, format='png', dpi=150, bbox_inches='tight', facecolor='#1a1a1a')
        buffer.seek(0)
        image_base64 = base64.b64encode(buffer.getvalue()).decode()
        plt.close()

        return f"data:image/png;base64,{image_base64}"

    def generate_hourly_heatmap(self, hourly_activity: dict, output_dir: str = ".") -> str:
        """Generate a heatmap of hourly activity"""
        if not hourly_activity:
            return ""

        # Create full 24-hour data
        hours = list(range(24))
        counts = [hourly_activity.get(h, 0) for h in hours]

        # Reshape for heatmap (1 week x 24 hours)
        # Assuming activity repeats weekly
        weekly_data = np.array([counts] * 7)

        fig, ax = plt.subplots(figsize=(12, 6))
        fig.patch.set_facecolor('#1a1a1a')

        # Create heatmap
        sns.heatmap(weekly_data,
                   cmap='YlOrRd',
                   annot=True,
                   fmt='d',
                   xticklabels=[f'{h:02d}:00' for h in hours],
                   yticklabels=['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'],
                   ax=ax,
                   cbar_kws={'label': 'Sessions'})

        ax.set_title('Activity Heatmap by Hour of Day', fontsize=18, fontweight='bold', pad=20)
        ax.set_xlabel('Hour of Day', fontsize=14, fontweight='bold')
        ax.set_ylabel('Day of Week', fontsize=14, fontweight='bold')

        plt.tight_layout()

        # Save as base64
        buffer = io.BytesIO()
        plt.savefig(buffer, format='png', dpi=150, bbox_inches='tight', facecolor='#1a1a1a')
        buffer.seek(0)
        image_base64 = base64.b64encode(buffer.getvalue()).decode()
        plt.close()

        return f"data:image/png;base64,{image_base64}"

    def generate_token_breakdown_chart(self, token_data: dict, output_dir: str = ".") -> str:
        """Generate a donut chart of token breakdown"""
        if not token_data or sum(token_data.values()) == 0:
            return ""

        fig, ax = plt.subplots(figsize=(10, 8))
        fig.patch.set_facecolor('#1a1a1a')
        ax.set_facecolor('#1a1a1a')

        # Prepare data
        labels = []
        sizes = []
        colors = []

        if token_data.get('input_tokens', 0) > 0:
            labels.append('Input Tokens')
            sizes.append(token_data['input_tokens'])
            colors.append(self.colors['blue'])

        if token_data.get('output_tokens', 0) > 0:
            labels.append('Output Tokens')
            sizes.append(token_data['output_tokens'])
            colors.append(self.colors['primary'])

        if token_data.get('cache_tokens', 0) > 0:
            labels.append('Cache Tokens')
            sizes.append(token_data['cache_tokens'])
            colors.append(self.colors['yellow'])

        # Create donut chart
        wedges, texts, autotexts = ax.pie(sizes, labels=labels, colors=colors, autopct='%1.1f%%',
                                          startangle=90, pctdistance=0.85)

        # Draw circle in center for donut effect
        centre_circle = plt.Circle((0,0), 0.70, fc='#1a1a1a')
        ax.add_artist(centre_circle)

        # Style text
        for autotext in autotexts:
            autotext.set_color('white')
            autotext.set_fontsize(12)
            autotext.set_fontweight('bold')

        for text in texts:
            text.set_fontsize(14)
            text.set_fontweight('bold')

        ax.set_title('Token Usage Breakdown', fontsize=18, fontweight='bold', pad=20)

        plt.tight_layout()

        # Save as base64
        buffer = io.BytesIO()
        plt.savefig(buffer, format='png', dpi=150, bbox_inches='tight', facecolor='#1a1a1a')
        buffer.seek(0)
        image_base64 = base64.b64encode(buffer.getvalue()).decode()
        plt.close()

        return f"data:image/png;base64,{image_base64}"