#!/usr/bin/env python3
"""
Next-generation interactive charts for Claude Code Wrapped 2025
Inspired by Spotify Wrapped, Apple Music Replay, and other 2024 year-in-review experiences
"""

try:
    import plotly.graph_objects as go
    import plotly.express as px
    from plotly.subplots import make_subplots
    import pandas as pd
    import numpy as np
    from datetime import datetime, timedelta
    import math
    HAS_PLOTLY = True
except ImportError:
    HAS_PLOTLY = False

class NextGenCharts:
    """Create innovative, engaging charts that tell a story"""

    def __init__(self):
        self.colors = {
            'primary': '#1DB954',      # Spotify green
            'accent': '#1ED760',        # Bright green
            'purple': '#9B59B6',       # Royal purple
            'blue': '#3498DB',         # Ocean blue
            'orange': '#E67E22',       # Sunset orange
            'pink': '#E91E63',         # Hot pink
            'teal': '#1ABC9C',         # Turquoise
            'yellow': '#F1C40F',       # Sunflower
            'red': '#E74C3C',          # Energetic red
            'gradient_start': '#FF6B6B', # Pink gradient
            'gradient_end': '#4ECDC4'   # Teal gradient
        }

    def create_coding_persona_sphere(self, projects_data, insights) -> str:
        """Create a 3D scatter plot showing coding personality - like Spotify's Audio Aura"""
        if not HAS_PLOTLY or not projects_data:
            return ""

        # Calculate metrics for each project
        project_metrics = []
        for name, data in projects_data.items():
            # X-axis: Project complexity (tokens per session)
            complexity = data.get('total_tokens', 0) / max(1, data.get('sessions', 1))

            # Y-axis: Innovation factor (based on project names and variety)
            innovation = self._calculate_innovation_score(name, data)

            # Z-axis: Consistency (sessions per active day)
            # Estimate days from first/last seen if available
            days = max(1, self._estimate_project_duration(data))
            consistency = data.get('sessions', 0) / days

            project_metrics.append({
                'name': name,
                'x': complexity,
                'y': innovation,
                'z': consistency,
                'tokens': data.get('total_tokens', 0),
                'sessions': data.get('sessions', 0),
                'type': self._categorize_project(name)
            })

        # Create 3D scatter
        fig = go.Figure(data=[go.Scatter3d(
            x=[p['x'] for p in project_metrics],
            y=[p['y'] for p in project_metrics],
            z=[p['z'] for p in project_metrics],
            mode='markers+text',
            text=[p['name'] for p in project_metrics],
            textposition='top center',
            textfont=dict(size=10, color='white'),
            marker=dict(
                size=[max(5, min(20, p['tokens']/100000)) for p in project_metrics],
                color=[self._get_persona_color(p['type']) for p in project_metrics],
                opacity=0.8,
                symbol='circle'
            ),
            hovertemplate='<b>%{text}</b><br>' +
                         'Complexity: %{x:,.0f} tokens/session<br>' +
                         'Innovation: %{y:.1f}%<br>' +
                         'Consistency: %{z:.1f} sessions/day<br>' +
                         'Total: %{customdata:,} tokens<extra></extra>',
            customdata=[p['tokens'] for p in project_metrics]
        )])

        # Note: 3D annotations in Plotly are complex, so we'll keep it clean

        fig.update_layout(
            title={
                'text': f'<span style="font-size:32px">Your Coding Persona Sphere</span><br>' +
                      f'<span style="font-size:20px; opacity:0.8">{insights.get("personality", "The Coder")}</span>',
                'x': 0.5, 'y': 0.95
            },
            font=dict(color='white'),
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            scene=dict(
                bgcolor='rgba(0,0,0,0)',
                xaxis=dict(
                    title='Project Complexity',
                    gridcolor='rgba(255,255,255,0.1)',
                    showbackground=True,
                    backgroundcolor='rgba(0,0,0,0.3)'
                ),
                yaxis=dict(
                    title='Innovation',
                    gridcolor='rgba(255,255,255,0.1)',
                    showbackground=True,
                    backgroundcolor='rgba(0,0,0,0.3)'
                ),
                zaxis=dict(
                    title='Consistency',
                    gridcolor='rgba(255,255,255,0.1)',
                    showbackground=True,
                    backgroundcolor='rgba(0,0,0,0.3)'
                ),
                camera=dict(
                    eye=dict(x=1.5, y=1.5, z=1.5),
                    center=dict(x=0, y=0, z=0)
                )
            ),
            height=700
        )

        return fig.to_html(full_html=False, include_plotlyjs='cdn', div_id="persona-sphere")

    def create_rhythm_timeline(self, daily_activity, insights) -> str:
        """Create a rhythm/wave pattern like Spotify's listening rhythm"""
        if not HAS_PLOTLY or not daily_activity:
            return ""

        # Convert to sorted list
        dates = sorted(daily_activity.keys())
        counts = [daily_activity[d] for d in dates]

        # Create a smooth wave pattern
        x = np.arange(len(counts))
        # Apply smoothing to create wave effect
        smooth_counts = self._smooth_series(counts, window=7)

        # Create filled area with gradient
        fig = go.Figure()

        # Add gradient fills for visual appeal
        colorscale = [
            [0, 'rgba(29, 185, 84, 0.1)'],
            [0.5, 'rgba(29, 185, 84, 0.3)'],
            [1, 'rgba(29, 185, 84, 0.6)']
        ]

        # Main wave
        fig.add_trace(go.Scatter(
            x=dates,
            y=smooth_counts,
            mode='lines',
            line=dict(width=3, color=self.colors['accent']),
            name='Coding Rhythm',
            hovertemplate='Date: %{x|%b %d}<br>Sessions: %{y}<extra></extra>',
            fill='tonexty',
            fillcolor='rgba(29, 185, 84, 0.2)'
        ))

        # Add peak markers for your most productive days
        peaks = self._find_peaks(counts)
        if peaks:
            fig.add_trace(go.Scatter(
                x=[dates[i] for i in peaks],
                y=[smooth_counts[i] for i in peaks],
                mode='markers',
                marker=dict(
                    size=15,
                    color=self.colors['yellow'],
                    symbol='star',
                    line=dict(width=2, color='white')
                ),
                name='Peak Days',
                hovertemplate='Peak Day: %{x|%b %d}<br>Sessions: %{y}<extra></extra>'
            ))

        # Add your coding "power hour" reference line
        if insights.get('power_hour'):
            avg_count = np.mean(counts)
            fig.add_hline(
                y=avg_count * 1.5,
                line_dash="dash",
                line_color=self.colors['purple'],
                annotation_text="Your Power Level",
                annotation_position="bottom right"
            )

        fig.update_layout(
            title={
                'text': '<span style="font-size:32px">Your Coding Rhythm</span><br>' +
                      '<span style="font-size:18px; opacity:0.8">The waves of your productivity</span>',
                'x': 0.5, 'y': 0.95
            },
            xaxis_title='',
            yaxis_title='Sessions per Day',
            font=dict(color='white'),
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            height=500,
            margin=dict(l=50, r=50, t=100, b=50),
            showlegend=False,
            xaxis=dict(
                gridcolor='rgba(255,255,255,0.05)',
                showgrid=True
            ),
            yaxis=dict(
                gridcolor='rgba(255,255,255,0.05)',
                showgrid=True
            )
        )

        return fig.to_html(full_html=False, include_plotlyjs='cdn', div_id="rhythm-timeline")

    def create_genre_cloud(self, projects_data) -> str:
        """Create a bubble chart like Spotify's music genres"""
        if not HAS_PLOTLY or not projects_data:
            return ""

        # Categorize projects into "genres" based on names and patterns
        genres = {}
        for name, data in projects_data.items():
            genre = self._detect_coding_genre(name)
            if genre not in genres:
                genres[genre] = {'count': 0, 'tokens': 0, 'projects': []}

            genres[genre]['count'] += 1
            genres[genre]['tokens'] += data.get('total_tokens', 0)
            genres[genre]['projects'].append(name)

        # Create bubble chart
        fig = go.Figure()

        genre_names = []
        bubble_sizes = []
        token_counts = []
        project_counts = []
        colors = []

        for genre, data in genres.items():
            genre_names.append(genre)
            # Size based on number of projects
            bubble_sizes.append(data['count'] * 30)
            token_counts.append(data['tokens'])
            project_counts.append(data['count'])
            colors.append(self._get_genre_color(genre))

        fig.add_trace(go.Scatter(
            x=token_counts,
            y=project_counts,
            mode='markers+text',
            marker=dict(
                size=bubble_sizes,
                color=colors,
                opacity=0.7,
                line=dict(width=2, color='white')
            ),
            text=genre_names,
            textposition='middle center',
            textfont=dict(size=14, color='white', family='Arial Black'),
            hovertemplate='<b>%{text}</b><br>' +
                         'Projects: %{y}<br>' +
                         'Total Tokens: %{x:,.0f}<br>' +
                         'Average: %{customdata:,.0f} tokens/project<extra></extra>',
            customdata=[tc/pc for tc, pc in zip(token_counts, project_counts)]
        ))

        fig.update_layout(
            title={
                'text': '<span style="font-size:32px">Your Coding Genres</span><br>' +
                      '<span style="font-size:18px; opacity:0.8">Where do you spend your time?</span>',
                'x': 0.5, 'y': 0.95
            },
            xaxis_title='Total Tokens (log scale)',
            yaxis_title='Number of Projects',
            font=dict(color='white'),
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            height=600,
            xaxis=dict(
                type='log',
                gridcolor='rgba(255,255,255,0.1)'
            ),
            yaxis=dict(
                gridcolor='rgba(255,255,255,0.1)'
            ),
            showlegend=False
        )

        return fig.to_html(full_html=False, include_plotlyjs='cdn', div_id="genre-cloud")

    def create_evolution_story(self, projects_data, sessions) -> str:
        """Create an immersive journey showing your coding evolution like a blockbuster movie"""
        if not HAS_PLOTLY or not sessions:
            return ""

        # Process sessions to create an epic journey
        monthly_data = {}
        milestones = []
        tech_evolution = {}

        for session in sessions:
            timestamp = session.get('start_time') or session.get('end_time')
            if timestamp:
                try:
                    dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
                    month_key = dt.strftime('%Y-%m')

                    if month_key not in monthly_data:
                        monthly_data[month_key] = {
                            'sessions': 0,
                            'tokens': 0,
                            'projects': set(),
                            'tech': set(),
                            'models': set(),
                            'first_day': dt.day
                        }

                    monthly_data[month_key]['sessions'] += 1
                    monthly_data[month_key]['tokens'] += session.get('total_tokens', 0)

                    # Extract rich tech data
                    project_path = session.get('project_path', '')
                    tech = self._extract_tech_from_path(project_path)
                    if tech:
                        monthly_data[month_key]['tech'].add(tech)
                        if tech not in tech_evolution:
                            tech_evolution[tech] = {'first_seen': month_key, 'usage_count': 0}
                        tech_evolution[tech]['usage_count'] += 1

                    # Track models
                    models = session.get('models', [])
                    monthly_data[month_key]['models'].update(models)

                except:
                    continue

        # Sort months and calculate cumulative metrics
        months = sorted(monthly_data.keys())
        cumulative_sessions = []
        cumulative_tokens = []
        tech_diversity = []

        total_ses = 0
        total_tok = 0
        for i, month in enumerate(months):
            total_ses += monthly_data[month]['sessions']
            total_tok += monthly_data[month]['tokens']
            cumulative_sessions.append(total_ses)
            cumulative_tokens.append(total_tok / 1000)  # Convert to thousands
            tech_diversity.append(len(monthly_data[month]['tech']))

        # Create the epic journey visualization
        fig = make_subplots(
            rows=3, cols=2,
            subplot_titles=[
                '<b>The Journey Begins</b><br><i>Your Coding Odyssey</i>',
                '<b>Technology Mastery</b><br><i>Skills Acquired</i>',
                '<b>Peak Performance</b><br><i>Productivity Metrics</i>',
                '<b>The Arsenal</b><br><i>Models Used</i>',
                '<b>Discoveries</b><br><i>New Technologies</i>',
                ''
            ],
            vertical_spacing=0.05,
            horizontal_spacing=0.05,
            specs=[[{"secondary_y": True}, {"secondary_y": False}],
                   [{"secondary_y": False}, {"secondary_y": False}],
                   [{"colspan": 2}, None]],
            row_heights=[0.35, 0.35, 0.3]
        )

        # Plot 1: The Journey - Sessions with dramatic fill
        fig.add_trace(
            go.Scatter(
                x=months,
                y=cumulative_sessions,
                mode='lines+markers',
                name='Sessions Completed',
                line=dict(width=4, color=self.colors['primary'], shape='spline'),
                marker=dict(size=8, color=self.colors['accent'], line=dict(width=2, color='white')),
                fill='tozeroy',
                fillcolor='rgba(29, 185, 84, 0.2)',
                hovertemplate='<b>%{x}</b><br>' +
                             'Sessions: %{y}<br>' +
                             'Month Avg: %{customdata}<extra></extra>',
                customdata=[monthly_data[m]['sessions'] for m in months]
            ),
            row=1, col=1
        )

        # Add token usage on secondary axis
        fig.add_trace(
            go.Scatter(
                x=months,
                y=cumulative_tokens,
                mode='lines+markers',
                name='Tokens (thousands)',
                line=dict(width=4, color=self.colors['orange'], shape='spline'),
                marker=dict(size=8, color=self.colors['yellow'], line=dict(width=2, color='white')),
                yaxis='y2',
                hovertemplate='<b>%{x}</b><br>' +
                             'Total Tokens: %{y:,.0f}k<br>' +
                             'This Month: %{customdata:,.0f}k<extra></extra>',
                customdata=[monthly_data[m]['tokens']/1000 for m in months]
            ),
            row=1, col=1, secondary_y=True
        )

        # Plot 2: Technology Mastery - Radial-like representation
        tech_names = []
        tech_months = []
        tech_intensities = []

        # Get top 10 technologies
        sorted_tech = sorted(tech_evolution.items(),
                           key=lambda x: x[1]['usage_count'],
                           reverse=True)[:10]

        for tech, data in sorted_tech:
            for month in months:
                if month in monthly_data and tech in monthly_data[month]['tech']:
                    tech_names.append(tech)
                    tech_months.append(month)
                    # Intensity based on cumulative usage
                    tech_intensities.append(data['usage_count'])

        # Create a bar chart that looks radial
        fig.add_trace(
            go.Bar(
                x=tech_names,
                y=tech_intensities,
                marker=dict(
                    color=[self._get_tech_color(tech) for tech in tech_names],
                    opacity=0.8,
                    line=dict(width=2, color='white')
                ),
                name='Tech Usage',
                hovertemplate='<b>%{x}</b><br>' +
                             'Usage Count: %{y}<br>' +
                             'First Used: ' + next((m for m in months if m in monthly_data and tech in monthly_data[m]['tech']), 'N/A') +
                             '<extra></extra>'
            ),
            row=1, col=2
        )

        # Plot 3: Peak Performance - Diverging metrics
        fig.add_trace(
            go.Scatter(
                x=months,
                y=[monthly_data[m]['sessions'] for m in months],
                mode='lines+markers',
                fill='tonexty',
                name='Monthly Sessions',
                line=dict(width=3, color=self.colors['blue']),
                marker=dict(size=10, symbol='diamond'),
                fillcolor='rgba(52, 152, 219, 0.3)',
                hovertemplate='<b>%{x}</b><br>Sessions: %{y}<extra></extra>'
            ),
            row=2, col=1
        )

        fig.add_trace(
            go.Scatter(
                x=months,
                y=[-len(monthly_data[m]['tech']) for m in months],
                mode='lines+markers',
                fill='tonexty',
                name='Tech Diversity',
                line=dict(width=3, color=self.colors['purple']),
                marker=dict(size=10, symbol='circle'),
                fillcolor='rgba(155, 89, 182, 0.3)',
                hovertemplate='<b>%{x}</b><br>Technologies: %{customdata}<extra></extra>',
                customdata=[len(monthly_data[m]['tech']) for m in months]
            ),
            row=2, col=1
        )

        # Plot 4: Model Arsenal - Timeline
        model_timeline = {}
        for month in months:
            for model in monthly_data[month]['models']:
                if model not in model_timeline:
                    model_timeline[model] = []
                model_timeline[model].append(month)

        colors = [self.colors['primary'], self.colors['blue'], self.colors['purple'],
                 self.colors['orange'], self.colors['pink'], self.colors['teal']]

        for i, (model, months_used) in enumerate(model_timeline.items()):
            fig.add_trace(
                go.Scatter(
                    x=months_used,
                    y=[i] * len(months_used),
                    mode='markers+lines',
                    name=model,
                    marker=dict(size=15, color=colors[i % len(colors)], symbol='star'),
                    line=dict(width=3, color=colors[i % len(colors)]),
                    hovertemplate=f'<b>{model}</b><br>Months: %{{x}}<extra></extra>'
                ),
                row=2, col=2
            )

        # Plot 5: Discoveries - Innovation timeline
        innovation_months = []
        innovation_names = []
        innovation_impact = []

        for month in months:
            new_tech = monthly_data[month]['tech']
            for tech in new_tech:
                if tech_evolution.get(tech, {}).get('first_seen') == month:
                    innovation_months.append(month)
                    innovation_names.append(tech)
                    innovation_impact.append(tech_evolution[tech]['usage_count'])

        if innovation_names:
            fig.add_trace(
                go.Scatter(
                    x=innovation_months,
                    y=innovation_impact,
                    mode='markers',
                    marker=dict(
                        size=[20 + i*5 for i in range(len(innovation_names))],
                        color=[self._get_tech_color(tech) for tech in innovation_names],
                        symbol='star',
                        line=dict(width=2, color='white'),
                        opacity=0.9
                    ),
                    text=innovation_names,
                    textposition='top center',
                    textfont=dict(size=12, color='white'),
                    name='Discoveries',
                    hovertemplate='<b>%{text}</b><br>' +
                                 'Discovered: %{x}<br>' +
                                 'Impact: %{y} uses<extra></extra>'
                ),
                row=3, col=1
            )

        # Epic styling
        fig.update_layout(
            title={
                'text': '<span style="font-size:40px">🚀 Your Coding Journey</span><br>' +
                      '<span style="font-size:24px; opacity:0.9">The Epic Story of 2024</span>',
                'x': 0.5, 'y': 0.98,
                'xanchor': 'center'
            },
            font=dict(color='white', family='Arial, sans-serif'),
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            height=1200,
            showlegend=False,
            margin=dict(l=50, r=50, t=120, b=50)
        )

        # Styling for each subplot
        for i in range(1, 4):
            for j in range(1, 3):
                fig.update_xaxes(
                    gridcolor='rgba(255,255,255,0.1)',
                    showgrid=True,
                    row=i, col=j
                )
                fig.update_yaxes(
                    gridcolor='rgba(255,255,255,0.1)',
                    showgrid=True,
                    row=i, col=j
                )

        # Special axis labels
        fig.update_yaxes(title_text="Sessions / Tech", row=1, col=1)
        fig.update_yaxes(title_text="Usage Count", row=1, col=2)
        fig.update_yaxes(title_text="Sessions / Tech Diversity", row=2, col=1)
        fig.update_yaxes(title_text="Model", row=2, col=2)
        fig.update_yaxes(title_text="Impact", row=3, col=1)
        fig.update_yaxes(title_text="Tokens (thousands)", row=1, col=1, secondary_y=True)

        return fig.to_html(full_html=False, include_plotlyjs='cdn', div_id="evolution-story")

    # Helper methods
    def _smooth_series(self, series, window=7):
        """Apply moving average smoothing"""
        if len(series) < window:
            return series

        smoothed = []
        for i in range(len(series)):
            start = max(0, i - window//2)
            end = min(len(series), i + window//2 + 1)
            smoothed.append(np.mean(series[start:end]))
        return smoothed

    def _find_peaks(self, series, threshold_factor=1.5):
        """Find peak days in the series"""
        if not series:
            return []

        mean_val = np.mean(series)
        threshold = mean_val * threshold_factor
        peaks = []

        for i, val in enumerate(series):
            if val > threshold:
                # Check if it's a local maximum
                if i == 0 or val >= series[i-1]:
                    if i == len(series)-1 or val >= series[i+1]:
                        peaks.append(i)

        return peaks

    def _calculate_innovation_score(self, name, data):
        """Calculate an innovation score based on project characteristics"""
        score = 50  # Base score

        # Boost for modern tech keywords
        innovation_keywords = ['ai', 'ml', 'neural', 'gpt', 'llm', 'blockchain', 'web3', 'quantum']
        name_lower = name.lower()
        for keyword in innovation_keywords:
            if keyword in name_lower:
                score += 15

        # Boost for project variety
        languages = data.get('languages', [])
        score += len(languages) * 5

        # Boost for token diversity (assuming complex projects use more tokens)
        tokens_per_session = data.get('total_tokens', 0) / max(1, data.get('sessions', 1))
        if tokens_per_session > 10000:
            score += 10

        return min(100, score)

    def _categorize_project(self, name):
        """Categorize project type"""
        name_lower = name.lower()
        if any(k in name_lower for k in ['ai', 'ml', 'neural', 'model']):
            return 'ai'
        elif any(k in name_lower for k in ['web', 'frontend', 'backend', 'api']):
            return 'web'
        elif any(k in name_lower for k in ['mobile', 'ios', 'android']):
            return 'mobile'
        elif any(k in name_lower for k in ['test', 'spec', 'quality']):
            return 'testing'
        elif any(k in name_lower for k in ['cloud', 'devops', 'k8s', 'deploy']):
            return 'infrastructure'
        else:
            return 'general'

    def _get_persona_color(self, project_type):
        """Get color based on project type/persona"""
        color_map = {
            'ai': self.colors['purple'],
            'web': self.colors['blue'],
            'mobile': self.colors['pink'],
            'testing': self.colors['orange'],
            'infrastructure': self.colors['teal'],
            'general': self.colors['primary']
        }
        return color_map.get(project_type, self.colors['primary'])

    def _detect_coding_genre(self, name):
        """Detect the "genre" of coding project"""
        name_lower = name.lower()

        if 'ai' in name_lower or 'ml' in name_lower:
            return '🤖 AI/ML'
        elif 'web' in name_lower or 'frontend' in name_lower:
            return '🌐 Web Dev'
        elif 'api' in name_lower or 'backend' in name_lower:
            return '⚙️ Backend'
        elif 'mobile' in name_lower or 'ios' in name_lower or 'android' in name_lower:
            return '📱 Mobile'
        elif 'test' in name_lower:
            return '✅ Testing'
        elif 'data' in name_lower:
            return '📊 Data Science'
        elif 'game' in name_lower:
            return '🎮 Gaming'
        elif 'bot' in name_lower:
            return '🤖 Bots'
        elif 'social' in name_lower:
            return '👥 Social'
        else:
            return '💻 General'

    def _get_genre_color(self, genre):
        """Get color for each genre"""
        color_map = {
            '🤖 AI/ML': self.colors['purple'],
            '🌐 Web Dev': self.colors['blue'],
            '⚙️ Backend': self.colors['orange'],
            '📱 Mobile': self.colors['pink'],
            '✅ Testing': self.colors['yellow'],
            '📊 Data Science': self.colors['teal'],
            '🎮 Gaming': self.colors['red'],
            '🤖 Bots': self.colors['accent'],
            '👥 Social': self.colors['primary'],
            '💻 General': self.colors['gradient_start']
        }
        return color_map.get(genre, self.colors['primary'])

    def _extract_tech_from_path(self, path):
        """Extract technology from project path"""
        path_lower = path.lower()

        if 'python' in path_lower or 'py' in path_lower:
            return 'Python'
        elif 'javascript' in path_lower or 'js' in path_lower:
            return 'JavaScript'
        elif 'typescript' in path_lower or 'ts' in path_lower:
            return 'TypeScript'
        elif 'react' in path_lower:
            return 'React'
        elif 'vue' in path_lower:
            return 'Vue'
        elif 'docker' in path_lower:
            return 'Docker'
        elif 'kubernetes' in path_lower or 'k8s' in path_lower:
            return 'Kubernetes'
        else:
            return None

    def _estimate_project_duration(self, data):
        """Estimate project duration in days"""
        # Default estimate based on sessions
        sessions = data.get('sessions', 0)
        if sessions > 30:
            return sessions / 5  # Assume 5 sessions per week on average
        elif sessions > 10:
            return sessions / 3  # Assume 3 sessions per week on average
        else:
            return 7  # Minimum 1 week

    def _get_tech_color(self, tech):
        """Get color for each tech"""
        color_map = {
            'Python': self.colors['blue'],
            'JavaScript': self.colors['yellow'],
            'TypeScript': self.colors['blue'],
            'React': self.colors['primary'],
            'Vue': self.colors['accent'],
            'Docker': self.colors['teal'],
            'Kubernetes': self.colors['purple'],
            'HTML': self.colors['orange'],
            'CSS': self.colors['pink'],
            'SQL': self.colors['red']
        }
        return color_map.get(tech, self.colors['primary'])

    def _calculate_persona_positions(self, project_metrics):
        """Calculate persona positions for 3D annotations (simplified)"""
        return []