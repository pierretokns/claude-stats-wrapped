#!/usr/bin/env python3
"""
Claude Code Wrapped Analyzer
Generates an interactive, shareable HTML report of your Claude Code usage
Inspired by Spotify Wrapped's viral success factors
"""

import json
import os
import sys
from datetime import datetime, timedelta
from pathlib import Path
from collections import Counter, defaultdict
import math
import argparse
import re

# Import utilities
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '.claude', 'utils'))
from date_helper import get_current_year, get_year_label
from claude_data_extractor import ClaudeDataExtractor
try:
    from next_gen_charts import NextGenCharts
    HAS_NEXT_GEN_CHARTS = True
except ImportError:
    HAS_NEXT_GEN_CHARTS = False
    print("Note: Install plotly for interactive charts: pip install plotly pandas")

# Get current year dynamically
CURRENT_YEAR = get_current_year()
YEAR_LABEL = get_year_label()

# Try to import optional dependencies
try:
    import matplotlib.pyplot as plt
    import matplotlib.dates as mdates
    import seaborn as sns
    plt.style.use('dark_background')
    HAS_PLOTTING = True
except ImportError:
    HAS_PLOTTING = False
    # Note: Commented out to avoid cluttering output
    # print("Note: Install matplotlib and seaborn for enhanced charts: pip install matplotlib seaborn")

# Color palette inspired by Spotify Wrapped
COLORS = {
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

class ClaudeWrappedAnalyzer:
    def __init__(self, history_path=None):
        self.history_path = history_path or Path.home() / ".claude" / "history.jsonl"
        self.sessions = []
        self.projects = {}
        self.daily_activity = defaultdict(int)
        self.hourly_activity = defaultdict(int)
        self.token_estimates = {}
        self.data_extractor = ClaudeDataExtractor()
        self.next_gen_charts = NextGenCharts() if HAS_NEXT_GEN_CHARTS else None

    def load_history(self):
        """Load and parse Claude Code history from multiple sources"""
        # First try to load from history.jsonl (legacy)
        legacy_sessions = []
        try:
            with open(self.history_path, 'r') as f:
                for line in f:
                    if line.strip():
                        session = json.loads(line)
                        legacy_sessions.append(session)
            print(f"✅ Loaded {len(legacy_sessions)} sessions from legacy history")
        except Exception as e:
            print(f"⚠️  Could not load legacy history: {e}")

        # Then load comprehensive data from projects directory
        try:
            project_sessions = self.data_extractor.get_all_project_sessions()
            print(f"✅ Loaded {len(project_sessions)} sessions from projects directory")

            # Combine both sources, preferring project data
            self.sessions = project_sessions if project_sessions else legacy_sessions
            self.enhanced_data = len(project_sessions) > 0

            if self.enhanced_data:
                print("📊 Using enhanced project data for accurate token counts")
            else:
                print("📊 Using legacy history with estimated tokens")

        except Exception as e:
            print(f"⚠️  Could not load project data: {e}")
            self.sessions = legacy_sessions
            self.enhanced_data = False

        return True

    def analyze_sessions(self):
        """Analyze sessions to extract insights"""
        if not self.sessions:
            return

        if self.enhanced_data:
            # Use the comprehensive data extractor
            project_summary = self.data_extractor.get_project_summary()

            # Convert to our format
            for project_path, data in project_summary['projects'].items():
                # Clean up project name - convert encoded path back to readable format
                if project_path.startswith('-Users-'):
                    # Format is: -Users-username-folder-path-encoded-with-dashes
                    # Remove the -Users- prefix
                    without_prefix = project_path[7:]  # Remove '-Users-'

                    # Find where username ends (first dash after -Users-)
                    # Then the rest is the actual path to the project
                    first_dash_pos = without_prefix.find('-')
                    if first_dash_pos > 0:
                        # Everything after first dash is the actual path
                        actual_path = without_prefix[first_dash_pos + 1:]
                        # Convert dashes back to path separators
                        project_name = actual_path.replace('-', '/')
                        # Clean up multiple slashes
                        project_name = '/'.join(filter(None, project_name.split('/')))
                    else:
                        # If no dash found, treat as single folder
                        project_name = without_prefix

                    # Get a clean display name
                    if '/' in project_name:
                        # Use the last part as the project name
                        display_name = project_name.split('/')[-1]
                        # But show full path in tooltips
                    else:
                        display_name = project_name

                    # Store both for different uses
                    project_display_name = display_name
                    project_full_path = project_name
                else:
                    project_display_name = project_path
                    project_full_path = project_path

                project_name = project_display_name  # Use clean name for display

                self.projects[project_name] = {
                    'sessions': data['sessions'],
                    'total_tokens': data['tokens']['total'],
                    'input_tokens': data['tokens']['input'],
                    'output_tokens': data['tokens']['output'],
                    'cache_tokens': data['tokens']['cache'],
                    'first_seen': data['first_seen'],
                    'last_seen': data['last_seen'],
                    'models': data['models'],
                    'languages': data['languages'],
                    'duration': data['duration'],
                    'full_path': project_full_path,  # Store full path for tooltips
                    'original_encoded': project_path   # Store original for reference
                }

                self.token_estimates[project_name] = {
                    'estimated_tokens': data['tokens']['total'],
                    'avg_tokens_per_session': data['tokens']['total'] // max(1, data['sessions'])
                }

            # Update activity patterns using the enhanced data structure
            daily_counts = {}
            hourly_counts = {}

            for session in self.sessions:
                # Use start_time or end_time from the enhanced session structure
                timestamp = session.get('start_time') or session.get('end_time')
                if timestamp:
                    try:
                        # Parse ISO 8601 timestamp
                        if isinstance(timestamp, str):
                            dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
                        else:
                            dt = datetime.fromtimestamp(timestamp / 1000)

                        date_key = dt.date()
                        hour_key = dt.hour

                        daily_counts[date_key] = daily_counts.get(date_key, 0) + 1
                        hourly_counts[hour_key] = hourly_counts.get(hour_key, 0) + 1
                    except Exception as e:
                        # Fallback: try to parse as milliseconds
                        try:
                            dt = datetime.fromtimestamp(timestamp / 1000)
                            date_key = dt.date()
                            hour_key = dt.hour
                            daily_counts[date_key] = daily_counts.get(date_key, 0) + 1
                            hourly_counts[hour_key] = hourly_counts.get(hour_key, 0) + 1
                        except:
                            pass

            # Update the activity dictionaries
            self.daily_activity = defaultdict(int)
            self.hourly_activity = defaultdict(int)
            self.daily_activity.update(daily_counts)
            self.hourly_activity.update(hourly_counts)
        else:
            # Fallback to legacy analysis
            for session in self.sessions:
                project = session.get('project', 'Unknown')
                if project not in self.projects:
                    self.projects[project] = {
                        'sessions': 0,
                        'total_chars': 0,
                        'total_tokens': 0,
                        'first_seen': session.get('timestamp', 0),
                        'last_seen': session.get('timestamp', 0),
                        'topics': []
                    }

                self.projects[project]['sessions'] += 1

                # Better token estimation from display text and other fields
                display_text = session.get('display', '')
                char_count = len(display_text)
                self.projects[project]['total_chars'] += char_count

                # More accurate token estimation
                pasted_content = session.get('pastedContents', {})
                pasted_chars = sum(len(str(v)) for v in pasted_content.values()) if pasted_content else 0

                estimated_tokens = self.estimate_tokens_from_text(display_text + str(pasted_content))
                self.projects[project]['total_tokens'] += estimated_tokens

                # Extract topics/themes from display text
                topics = self.extract_topics(display_text)
                self.projects[project]['topics'].extend(topics)

                # Update timestamps
                ts = session.get('timestamp', 0)
                if ts > self.projects[project]['last_seen']:
                    self.projects[project]['last_seen'] = ts

                # Analyze temporal patterns
                if ts:
                    dt = datetime.fromtimestamp(ts / 1000)
                    self.daily_activity[dt.date()] += 1
                    self.hourly_activity[dt.hour] += 1

            # Calculate token estimates
            for project, data in self.projects.items():
                self.token_estimates[project] = {
                    'estimated_tokens': data['total_tokens'],
                    'avg_tokens_per_session': data['total_tokens'] // max(1, data['sessions'])
                }

    def estimate_tokens_from_text(self, text):
        """Estimate token count from text using better heuristics"""
        if not text:
            return 0

        # Different tokenization patterns for different content types
        # Code typically has more tokens per character than natural language

        # Count code-specific patterns that increase token density
        code_patterns = [
            r'\bdef\s+\w+\s*\(',  # Function definitions
            r'\bclass\s+\w+',     # Class definitions
            r'\bimport\s+\w+',    # Import statements
            r'\bfrom\s+\w+\s+import',  # From imports
            r'\w+\.\w+',          # Method calls
            r'\w+\([^)]*\)',      # Function calls
            r'\[\w+\]',           # Array access
            r'\{\w+\}',           # Object access
            r'<[^>]+>',           # HTML/XML tags
            r'https?://\S+',      # URLs
        ]

        # Count occurrences of code patterns
        code_density = 0
        for pattern in code_patterns:
            matches = re.findall(pattern, text)
            code_density += len(matches)

        # Base character count
        char_count = len(text)

        # Adjust token estimation based on content type
        # More code patterns = higher token density
        if code_density > char_count / 50:  # High code density
            tokens_per_char = 1/2.5  # ~2.5 chars per token for dense code
        elif code_density > char_count / 100:  # Medium code density
            tokens_per_char = 1/3.0  # ~3 chars per token
        else:  # Low code density (more natural language)
            tokens_per_char = 1/4.0  # ~4 chars per token

        # Estimate with some padding for Claude's responses
        # Assume responses are roughly 2-3x the input length
        input_tokens = int(char_count * tokens_per_char)
        estimated_response_tokens = input_tokens * 2.5  # Guess at response length

        return int(input_tokens + estimated_response_tokens)

    def extract_topics(self, text):
        """Extract programming topics from display text"""
        topics = []
        tech_keywords = {
            'python': ['python', '.py', 'pip', 'import', 'def '],
            'javascript': ['javascript', 'js', 'node', 'npm', '.js', 'react', 'vue'],
            'docker': ['docker', 'dockerfile', 'container', 'docker-compose'],
            'git': ['git', 'commit', 'branch', 'merge', 'pull', 'push'],
            'ai/ml': ['model', 'training', 'neural', 'tensorflow', 'pytorch', 'llm', 'gpt'],
            'database': ['sql', 'database', 'query', 'mysql', 'postgres'],
            'web': ['http', 'api', 'rest', 'endpoint', 'frontend', 'backend'],
            'testing': ['test', 'pytest', 'jest', 'unit test'],
            'devops': ['kubernetes', 'k8s', 'ci/cd', 'deploy', 'aws', 'gcp', 'azure']
        }

        text_lower = text.lower()
        for topic, keywords in tech_keywords.items():
            if any(keyword in text_lower for keyword in keywords):
                topics.append(topic)

        return topics[:3]  # Limit to top 3 topics per session

    def generate_insights(self):
        """Generate personalized insights like Spotify Wrapped"""
        total_sessions = len(self.sessions)
        total_days = len(self.daily_activity)
        avg_sessions_per_day = total_sessions / max(1, total_days)

        # Find "power hours" - most active hours
        if self.hourly_activity:
            power_hour = max(self.hourly_activity.items(), key=lambda x: x[1])[0]
        else:
            power_hour = 14  # Default to 2 PM

        # Top project
        top_project = max(self.projects.items(), key=lambda x: x[1]['sessions']) if self.projects else None

        # Calculate "streaks" - consecutive days with activity
        if self.daily_activity:
            sorted_dates = sorted(self.daily_activity.keys())
            current_streak = 1
            max_streak = 1

            for i in range(1, len(sorted_dates)):
                if sorted_dates[i] - sorted_dates[i-1] == timedelta(days=1):
                    current_streak += 1
                    max_streak = max(max_streak, current_streak)
                else:
                    current_streak = 1
        else:
            max_streak = 0

        # Developer personality type based on patterns
        personality = self.determine_developer_personality()

        # "Sound Town" equivalent - coding city match
        coding_city = self.match_coding_city()

        # Calculate total tokens (use actual data if available)
        if self.enhanced_data:
            total_input_tokens = sum(data.get('input_tokens', 0) for data in self.projects.values())
            total_output_tokens = sum(data.get('output_tokens', 0) for data in self.projects.values())
            total_cache_tokens = sum(data.get('cache_tokens', 0) for data in self.projects.values())
            total_tokens = total_input_tokens + total_output_tokens  # Ignore cache tokens
        else:
            total_tokens = sum(data['estimated_tokens'] for data in self.token_estimates.values())
            total_input_tokens = total_output_tokens = total_cache_tokens = None

        insights = {
            'total_sessions': total_sessions,
            'active_days': total_days,
            'avg_sessions_per_day': round(avg_sessions_per_day, 1),
            'power_hour': power_hour,
            'top_project': top_project[0] if top_project else 'None',
            'max_streak': max_streak,
            'personality': personality,
            'coding_city': coding_city,
            'total_estimated_tokens': total_tokens,
            'enhanced_data': self.enhanced_data
        }

        # Add detailed token breakdown if available
        if self.enhanced_data and total_input_tokens is not None:
            insights.update({
                'total_input_tokens': total_input_tokens,
                'total_output_tokens': total_output_tokens,
                'total_cache_tokens': total_cache_tokens
            })

        return insights

    def determine_developer_personality(self):
        """Determine developer personality type like Spotify's Audio Aura"""
        if not self.projects:
            return "The Explorer"

        # Analyze project diversity and patterns
        num_projects = len(self.projects)
        total_sessions = len(self.sessions)

        # Check for specific patterns
        topics = []
        for project_data in self.projects.values():
            # Extract topics from languages or use defaults
            if 'languages' in project_data:
                topics.extend(project_data['languages'])
            else:
                # Fallback: extract from project name
                project_name = project_data.get('name', '').lower()
                if 'python' in project_name:
                    topics.append('python')
                elif 'javascript' in project_name or 'js' in project_name:
                    topics.append('javascript')
                elif 'ai' in project_name or 'ml' in project_name:
                    topics.append('ai/ml')
                else:
                    topics.append('general')

        topic_counts = Counter(topics)
        top_topics = topic_counts.most_common(3)

        # Determine personality based on patterns
        if num_projects > 10:
            return "The Polyglot Explorer"  # Works on many projects
        elif 'ai/ml' in [t[0] for t in top_topics]:
            return "The AI Pioneer"  # Focus on AI/ML
        elif 'docker' in [t[0] for t in top_topics] and 'kubernetes' in topics:
            return "The Cloud Architect"  # Devops focused
        elif any('testing' in t for t in top_topics):
            return "The Quality Guardian"  # Testing focused
        elif 'git' in [t[0] for t in top_topics]:
            return "The Collaboration Master"  # Git heavy user
        else:
            return "The Full Stack Creator"  # General developer

    def match_coding_city(self):
        """Match user with a city based on their coding patterns"""
        # This is a fun feature like Spotify's Sound Town
        if not self.projects:
            return "San Francisco, CA"

        # Simple matching based on project characteristics
        total_tokens = sum(data['estimated_tokens'] for data in self.token_estimates.values())

        if total_tokens > 100000:
            return "Silicon Valley, CA"  # Heavy users
        elif len(self.projects) > 5:
            return "Austin, TX"  # Multi-project developers
        elif any('ai/ml' in data['topics'] for data in self.projects.values()):
            return "Cambridge, MA"  # AI/ML hub
        elif total_tokens > 50000:
            return "Seattle, WA"  # Microsoft/Amazon influence
        else:
            return "Portland, OR"  # Rising tech scene

    def generate_charts(self):
        """Generate all next-generation interactive charts"""
        if not self.next_gen_charts:
            return {}

        charts = {}
        insights = self.generate_insights()

        # 1. Coding Persona Sphere (3D scatter)
        charts['persona'] = self.next_gen_charts.create_coding_persona_sphere(self.projects, insights)

        # 2. Rhythm Timeline (wave pattern)
        daily_dict = dict(self.daily_activity)
        if daily_dict:
            charts['rhythm'] = self.next_gen_charts.create_rhythm_timeline(daily_dict, insights)

        # 3. Genre Cloud (bubble chart)
        charts['genres'] = self.next_gen_charts.create_genre_cloud(self.projects)

        # 4. Evolution Story (timeline with tech stack)
        if self.enhanced_data and self.sessions:
            charts['evolution'] = self.next_gen_charts.create_evolution_story(self.projects, self.sessions)

        return charts

    def generate_html_report(self, output_file=f"claude_wrapped_{YEAR_LABEL}.html"):
        """Generate an interactive HTML report"""
        insights = self.generate_insights()
        charts = self.generate_charts()

        html = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Claude Code Wrapped {YEAR_LABEL} 🎯</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}

        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: linear-gradient(135deg, {COLORS['secondary']} 0%, #2C2C2C 100%);
            color: white;
            min-height: 100vh;
            overflow-x: hidden;
        }}

        .container {{
            max-width: 100%;
            margin: 0 auto;
            padding: 20px;
        }}

        .slide {{
            min-height: 100vh;
            display: flex;
            flex-direction: column;
            justify-content: center;
            align-items: center;
            padding: 40px 20px;
            opacity: 0;
            transform: translateY(50px);
            animation: fadeInUp 0.8s forwards;
        }}

        .slide:nth-child(even) {{
            background: rgba(255, 255, 255, 0.05);
        }}

        @keyframes fadeInUp {{
            to {{
                opacity: 1;
                transform: translateY(0);
            }}
        }}

        h1 {{
            font-size: 3.5em;
            margin-bottom: 20px;
            text-align: center;
            background: linear-gradient(45deg, {COLORS['primary']}, {COLORS['accent']});
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
        }}

        h2 {{
            font-size: 2.5em;
            margin-bottom: 30px;
            text-align: center;
        }}

        .big-number {{
            font-size: 6em;
            font-weight: bold;
            color: {COLORS['primary']};
            text-shadow: 0 0 20px rgba(29, 185, 84, 0.5);
            margin: 20px 0;
        }}

        .stat-card {{
            background: rgba(255, 255, 255, 0.1);
            border-radius: 20px;
            padding: 30px;
            margin: 20px 0;
            backdrop-filter: blur(10px);
            border: 1px solid rgba(255, 255, 255, 0.1);
            transform: scale(0.9);
            animation: popIn 0.5s forwards;
            animation-delay: 0.3s;
        }}

        @keyframes popIn {{
            to {{
                transform: scale(1);
            }}
        }}

        .personality-badge {{
            background: linear-gradient(135deg, {COLORS['purple']}, {COLORS['pink']});
            border-radius: 15px;
            padding: 20px 40px;
            font-size: 1.5em;
            font-weight: bold;
            margin: 20px 0;
            box-shadow: 0 10px 30px rgba(155, 89, 182, 0.3);
        }}

        .project-bar {{
            width: 100%;
            max-width: 600px;
            margin: 10px 0;
        }}

        .project-name {{
            font-size: 1.1em;
            margin-bottom: 5px;
        }}

        .bar-container {{
            background: rgba(255, 255, 255, 0.1);
            border-radius: 10px;
            height: 30px;
            overflow: hidden;
        }}

        .bar-fill {{
            height: 100%;
            background: linear-gradient(90deg, {COLORS['primary']}, {COLORS['accent']});
            border-radius: 10px;
            transition: width 1s ease-out;
            width: 0%;
        }}

        .share-buttons {{
            position: fixed;
            bottom: 20px;
            right: 20px;
            display: flex;
            gap: 10px;
            z-index: 1000;
        }}

        .share-btn {{
            background: {COLORS['primary']};
            color: white;
            border: none;
            border-radius: 50px;
            padding: 15px 30px;
            font-size: 1em;
            cursor: pointer;
            transition: all 0.3s;
            font-weight: bold;
        }}

        .share-btn:hover {{
            transform: scale(1.1);
            box-shadow: 0 5px 20px rgba(29, 185, 84, 0.4);
        }}

        .emoji {{
            font-size: 2em;
            margin: 0 10px;
        }}

        .footer {{
            text-align: center;
            padding: 40px 20px;
            background: rgba(0, 0, 0, 0.3);
        }}

        @media (max-width: 768px) {{
            h1 {{ font-size: 2.5em; }}
            h2 {{ font-size: 2em; }}
            .big-number {{ font-size: 4em; }}
            .stat-card {{ padding: 20px; }}
            .share-buttons {{ position: relative; bottom: auto; right: auto; justify-content: center; margin-top: 40px; }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <!-- Slide 1: Title -->
        <div class="slide">
            <h1>Claude Code Wrapped {YEAR_LABEL}</h1>
            <p style="font-size: 1.5em; margin-bottom: 30px;">Your Year in AI-Assisted Development</p>
            <div class="emoji">🚀✨</div>
        </div>

        <!-- Slide 2: Total Sessions -->
        <div class="slide" style="animation-delay: 0.2s;">
            <h2>You've been busy!</h2>
            <div class="big-number">{insights['total_sessions']}</div>
            <p style="font-size: 1.5em;">AI-powered coding sessions</p>
            <div class="stat-card">
                <p>That's <strong>{insights['avg_sessions_per_day']}</strong> sessions per active day! { '🔥' if insights['avg_sessions_per_day'] > 5 else '💪' }</p>
            </div>
        </div>

        <!-- Slide 3: Developer Personality -->
        <div class="slide" style="animation-delay: 0.4s;">
            <h2>Your Developer Personality</h2>
            <div class="personality-badge">
                {insights['personality']}
            </div>
            <p style="font-size: 1.3em; text-align: center; max-width: 600px;">
                {self.get_personality_description(insights['personality'])}
            </p>
        </div>

        <!-- Slide 4: Coding City -->
        <div class="slide" style="animation-delay: 0.6s;">
            <h2>Your Coding Soulmate City</h2>
            <div class="big-number">🏙️</div>
            <h3 style="font-size: 2em; color: {COLORS['accent']};">{insights['coding_city']}</h3>
            <p style="font-size: 1.3em; margin-top: 20px;">This city's tech scene matches your coding style perfectly!</p>
        </div>

        <!-- Slide 5: Coding Persona Sphere -->
        <div class="slide" style="animation-delay: 0.8s;">
            <p style="opacity: 0.8; margin-bottom: 10px;">Rotate and zoom to explore your coding universe</p>
            {charts.get('persona', '<p>No persona data available</p>')}
        </div>

        <!-- Slide 6: Your Coding Rhythm -->
        <div class="slide" style="animation-delay: 1.0s;">
            <p style="opacity: 0.8; margin-bottom: 10px;">Feel the beat of your productivity</p>
            {charts.get('rhythm', '<p>No rhythm data available</p>')}
        </div>

        <!-- Slide 7: Your Coding Genres -->
        <div class="slide" style="animation-delay: 1.2s;">
            <p style="opacity: 0.8; margin-bottom: 10px;">Size shows project count, position shows expertise</p>
            {charts.get('genres', '<p>No genre data available</p>')}
        </div>

        <!-- Slide 8: Your Evolution Story -->
        <div class="slide" style="animation-delay: 1.4s;">
            <p style="opacity: 0.8; margin-bottom: 10px;">Watch yourself grow over time</p>
            {charts.get('evolution', '<p>No evolution data available</p>')}
        </div>

        <!-- Slide 9: Power Stats -->
        <div class="slide" style="animation-delay: 1s;">
            <h2>Power Developer Stats</h2>
            <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 20px; max-width: 800px;">
                <div class="stat-card">
                    <div style="font-size: 2em; color: {COLORS['yellow']};">⚡</div>
                    <div style="font-size: 2em; font-weight: bold;">{insights['power_hour']}:00</div>
                    <p>Your most productive hour</p>
                </div>
                <div class="stat-card">
                    <div style="font-size: 2em; color: {COLORS['orange']};">🔥</div>
                    <div style="font-size: 2em; font-weight: bold;">{insights['max_streak']}</div>
                    <p>Longest coding streak</p>
                </div>
                <div class="stat-card">
                    <div style="font-size: 2em; color: {COLORS['teal']};">📊</div>
                    <div style="font-size: 2em; font-weight: bold;">{insights['total_estimated_tokens']:,}</div>
                    <p>Tokens generated</p>
                </div>
            </div>
        </div>

        <!-- Footer -->
        <div class="footer">
            <p>Generated with ❤️ by Claude Code Wrapped Analyzer</p>
            <p style="margin-top: 10px; opacity: 0.7;">Your AI coding companion for {YEAR_LABEL}</p>
        </div>
    </div>

    <div class="share-buttons">
        <button class="share-btn" onclick="shareToSocial()">Share Your Wrapped 📤</button>
        <button class="share-btn" onclick="downloadResults()">Download PDF 📄</button>
    </div>

    <script>
        // Animate bars when they come into view
        const observer = new IntersectionObserver((entries) => {{
            entries.forEach(entry => {{
                if (entry.isIntersecting) {{
                    const bars = entry.target.querySelectorAll('.bar-fill');
                    bars.forEach((bar, index) => {{
                        setTimeout(() => {{
                            bar.style.width = bar.dataset.width;
                        }}, index * 100);
                    }});
                }}
            }});
        }});

        document.querySelectorAll('.slide').forEach(slide => {{
            observer.observe(slide);
        }});

        function shareToSocial() {{
            const text = "Check out my Claude Code Wrapped {YEAR_LABEL}! I had " + {insights['total_sessions']} + " AI-powered coding sessions and my developer personality is '{insights['personality']}'! 🚀";

            if (navigator.share) {{
                navigator.share({{
                    title: 'Claude Code Wrapped {YEAR_LABEL}',
                    text: text,
                    url: window.location.href
                }});
            }} else {{
                // Fallback: copy to clipboard
                navigator.clipboard.writeText(text);
                alert('Results copied to clipboard! Paste them to share.');
            }}
        }}

        function downloadResults() {{
            window.print();
        }}

        // Add keyboard navigation
        let currentSlide = 0;
        const slides = document.querySelectorAll('.slide');

        document.addEventListener('keydown', (e) => {{
            if (e.key === 'ArrowDown' || e.key === ' ') {{
                e.preventDefault();
                currentSlide = Math.min(currentSlide + 1, slides.length - 1);
                slides[currentSlide].scrollIntoView({{ behavior: 'smooth' }});
            }} else if (e.key === 'ArrowUp') {{
                e.preventDefault();
                currentSlide = Math.max(currentSlide - 1, 0);
                slides[currentSlide].scrollIntoView({{ behavior: 'smooth' }});
            }}
        }});
    </script>
</body>
</html>
        """

        # Write HTML file
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(html)

        print(f"✅ Generated interactive report: {output_file}")
        return output_file

    def generate_project_bars(self):
        """Generate HTML for project usage bars"""
        if not self.projects:
            return "<p>No project data available</p>"

        # Sort projects by session count
        sorted_projects = sorted(self.projects.items(), key=lambda x: x[1]['sessions'], reverse=True)[:5]
        max_sessions = sorted_projects[0][1]['sessions'] if sorted_projects else 1

        html = ""
        for i, (project, data) in enumerate(sorted_projects):
            width = (data['sessions'] / max_sessions) * 100
            project_name = project.split('/')[-1] if '/' in project else project
            if len(project_name) > 30:
                project_name = project_name[:27] + "..."

            html += f"""
            <div class="project-bar">
                <div class="project-name">{project_name}</div>
                <div class="bar-container">
                    <div class="bar-fill" data-width="{width}%"></div>
                </div>
                <div style="margin-top: 5px; opacity: 0.8;">{data['sessions']} sessions</div>
            </div>
            """

        return html

    def get_personality_description(self, personality):
        """Get description for developer personality type"""
        descriptions = {
            "The AI Pioneer": "You're at the forefront of AI innovation, pushing boundaries with machine learning and intelligent systems.",
            "The Cloud Architect": "You build scalable, distributed systems that power modern applications in the cloud.",
            "The Polyglot Explorer": "Your curiosity knows no bounds - you explore many languages, frameworks, and technologies.",
            "The Quality Guardian": "You ensure excellence through rigorous testing and quality assurance practices.",
            "The Collaboration Master": "You thrive in team environments, mastering the art of version control and collaborative development.",
            "The Full Stack Creator": "You're a versatile developer who can tackle anything from frontend design to backend infrastructure."
        }
        return descriptions.get(personality, "You're a unique developer with your own special approach to building amazing things.")

def main():
    parser = argparse.ArgumentParser(description=f"Claude Code Wrapped {CURRENT_YEAR} - Generate your year in review")
    parser.add_argument("--history", help="Path to history.jsonl file", default=None)
    parser.add_argument("--output", help="Output HTML file", default=f"claude_wrapped_{YEAR_LABEL}.html")
    parser.add_argument("--json", help="Also output JSON data", action="store_true")

    args = parser.parse_args()

    print(f"🎯 Claude Code Wrapped {CURRENT_YEAR} - Year in Review")
    print("=" * 50)

    analyzer = ClaudeWrappedAnalyzer(args.history)

    if not analyzer.load_history():
        sys.exit(1)

    print("📊 Analyzing your coding patterns...")
    analyzer.analyze_sessions()

    print("📝 Generating insights...")
    insights = analyzer.generate_insights()

    print("\n" + "=" * 50)
    print(f"🎉 YOUR CLAUDE CODE WRAPPED {CURRENT_YEAR}:")
    print("=" * 50)
    print(f"📈 Total Sessions: {insights['total_sessions']}")
    print(f"🔥 Active Days: {insights['active_days']}")
    print(f"⚡ Avg Sessions/Day: {insights['avg_sessions_per_day']}")
    print(f"🏙️ Your Coding City: {insights['coding_city']}")
    print(f"🎭 Developer Personality: {insights['personality']}")
    print(f"⏰ Power Hour: {insights['power_hour']}:00")

    # Show token information
    if insights.get('enhanced_data') and insights.get('total_input_tokens') is not None:
        print(f"📊 Total Input Tokens: {insights['total_input_tokens']:,}")
        print(f"📤 Total Output Tokens: {insights['total_output_tokens']:,}")
        print(f"💾 Total Cache Tokens: {insights['total_cache_tokens']:,}")
        print(f"📈 Total Tokens (I+O): {insights['total_estimated_tokens']:,}")
    else:
        print(f"📊 Estimated Tokens: {insights['total_estimated_tokens']:,}")
    print("=" * 50)

    print("\n🎨 Generating interactive HTML report...")
    output_file = analyzer.generate_html_report(args.output)

    if args.json:
        # Also output JSON for further analysis
        json_file = args.output.replace('.html', '.json')
        with open(json_file, 'w') as f:
            json.dump({
                'insights': insights,
                'projects': analyzer.projects,
                'token_estimates': analyzer.token_estimates,
                'generated_at': datetime.now().isoformat()
            }, f, indent=2)
        print(f"📄 JSON data saved to: {json_file}")

    print(f"\n🚀 Opening {output_file} in your default browser...")
    print("💡 Tip: Use arrow keys or spacebar to navigate through slides")

    # Auto-open in default browser
    import webbrowser
    import os
    file_path = os.path.abspath(output_file)
    webbrowser.open(f'file://{file_path}')

if __name__ == "__main__":
    main()