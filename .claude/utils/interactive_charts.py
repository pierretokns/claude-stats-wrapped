#!/usr/bin/env python3
"""
Interactive chart generator using Plotly for Claude Code Wrapped reports
"""

try:
    import plotly.graph_objects as go
    import plotly.express as px
    from plotly.subplots import make_subplots
    import plotly.io as pio
    import pandas as pd
    HAS_PLOTLY = True
except ImportError:
    HAS_PLOTLY = False
    print("Note: Install plotly for interactive charts: pip install plotly pandas")

class InteractiveChartGenerator:
    """Generate interactive charts using Plotly"""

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

    def generate_project_usage_chart(self, projects_data: dict) -> str:
        """Generate interactive horizontal bar chart for project usage"""
        if not HAS_PLOTLY:
            return ""

        # Prepare data
        projects = []
        tokens = []
        sessions = []
        avg_tokens = []

        for project_name, data in projects_data.items():
            projects.append(project_name)
            total_tokens = data.get('total_tokens', 0)
            session_count = data.get('sessions', 1)
            tokens.append(total_tokens)
            sessions.append(session_count)
            avg_tokens.append(total_tokens // session_count if session_count > 0 else 0)

        # Sort by tokens and take top 15
        sorted_data = sorted(zip(projects, tokens, sessions, avg_tokens),
                            key=lambda x: x[1], reverse=True)[:15]

        if not sorted_data:
            return ""

        projects, tokens, sessions, avg_tokens = zip(*sorted_data)

        # Create figure
        fig = go.Figure()

        # Add bars for tokens
        fig.add_trace(go.Bar(
            y=projects,
            x=tokens,
            orientation='h',
            name='Total Tokens',
            marker_color=self.colors['primary'],
            hovertemplate='<b>%{y}</b><br>' +
                         'Tokens: %{x:,.0f}<br>' +
                         'Sessions: %{customdata}<br>' +
                         'Avg Tokens/Session: %{text:,.0f}<extra></extra>',
            customdata=sessions,
            text=[f'{t:,.0f}' for t in avg_tokens],
            textposition='none'
        ))

        # Update layout
        fig.update_layout(
            title={
                'text': 'Your Most Active Projects',
                'x': 0.5,
                'font': {'size': 24, 'color': 'white'}
            },
            xaxis_title='Total Tokens',
            yaxis_title='Project',
            font=dict(color='white', size=14),
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            height=max(600, len(projects) * 35),
            margin=dict(l=200, r=50, t=80, b=50),
            showlegend=False
        )

        # Update axes
        fig.update_xaxes(
            gridcolor='rgba(255,255,255,0.1)',
            tickformat=',.0f'
        )
        fig.update_yaxes(
            gridcolor='rgba(255,255,255,0.1)'
        )

        return fig.to_html(full_html=False, include_plotlyjs='cdn', div_id="project-chart")

    def generate_activity_timeline(self, daily_activity: dict) -> str:
        """Generate interactive timeline of daily activity"""
        if not HAS_PLOTLY or not daily_activity:
            return ""

        # Convert to DataFrame
        dates = sorted(daily_activity.keys())
        counts = [daily_activity[date] for date in dates]

        # Create DataFrame for easier manipulation
        df = pd.DataFrame({
            'date': pd.to_datetime(dates),
            'sessions': counts
        })

        # Calculate 7-day rolling average
        df['rolling_avg'] = df['sessions'].rolling(window=7, center=True).mean()

        # Create figure with secondary y-axis
        fig = make_subplots(
            rows=2, cols=1,
            shared_xaxes=True,
            vertical_spacing=0.05,
            row_heights=[0.7, 0.3]
        )

        # Add bar chart for daily sessions
        fig.add_trace(
            go.Bar(
                x=df['date'],
                y=df['sessions'],
                name='Daily Sessions',
                marker_color=self.colors['blue'],
                opacity=0.7,
                hovertemplate='Date: %{x|%b %d, %Y}<br>Sessions: %{y}<extra></extra>'
            ),
            row=1, col=1
        )

        # Add line for rolling average
        fig.add_trace(
            go.Scatter(
                x=df['date'],
                y=df['rolling_avg'],
                mode='lines',
                name='7-Day Average',
                line=dict(color=self.colors['accent'], width=3),
                hovertemplate='Date: %{x|%b %d, %Y}<br>Avg: %{y:.1f} sessions/day<extra></extra>'
            ),
            row=1, col=1
        )

        # Add cumulative sessions
        df['cumulative'] = df['sessions'].cumsum()
        fig.add_trace(
            go.Scatter(
                x=df['date'],
                y=df['cumulative'],
                mode='lines',
                name='Total Sessions',
                fill='tozeroy',
                line=dict(color=self.colors['purple'], width=2),
                fillcolor=f'rgba({155, 89, 182}, 0.3)',
                hovertemplate='Date: %{x|%b %d, %Y}<br>Total: %{y:,.0f} sessions<extra></extra>'
            ),
            row=2, col=1
        )

        # Update layout
        fig.update_layout(
            title={
                'text': 'Your Coding Activity Over Time',
                'x': 0.5,
                'font': {'size': 24, 'color': 'white'}
            },
            font=dict(color='white', size=14),
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            height=700,
            margin=dict(l=50, r=50, t=80, b=50),
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="right",
                x=1
            )
        )

        # Update axes
        fig.update_xaxes(gridcolor='rgba(255,255,255,0.1)')
        fig.update_yaxes(gridcolor='rgba(255,255,255,0.1)')
        fig.update_yaxes(title_text="Sessions per Day", row=1, col=1)
        fig.update_yaxes(title_text="Cumulative Sessions", row=2, col=1)
        fig.update_xaxes(title_text="Date", row=2, col=1)

        return fig.to_html(full_html=False, include_plotlyjs='cdn', div_id="activity-chart")

    def generate_token_analysis(self, enhanced_data: bool, projects_data: dict = None) -> str:
        """Generate comprehensive token usage analysis"""
        if not HAS_PLOTLY or not enhanced_data or not projects_data:
            return ""

        # Collect all token data
        project_names = []
        input_tokens = []
        output_tokens = []
        cache_tokens = []

        for project, data in projects_data.items():
            if data.get('input_tokens', 0) > 0 or data.get('output_tokens', 0) > 0:
                project_names.append(project)
                input_tokens.append(data.get('input_tokens', 0))
                output_tokens.append(data.get('output_tokens', 0))
                cache_tokens.append(data.get('cache_tokens', 0))

        if not project_names:
            return ""

        # Create stacked bar chart
        fig = go.Figure()

        # Add traces for each token type
        fig.add_trace(go.Bar(
            name='Input Tokens',
            x=project_names,
            y=input_tokens,
            marker_color=self.colors['blue'],
            hovertemplate='<b>%{x}</b><br>Input: %{y:,.0f}<extra></extra>'
        ))

        fig.add_trace(go.Bar(
            name='Output Tokens',
            x=project_names,
            y=output_tokens,
            marker_color=self.colors['primary'],
            hovertemplate='<b>%{x}</b><br>Output: %{y:,.0f}<extra></extra>'
        ))

        # Only add cache if there are any
        if any(cache_tokens):
            fig.add_trace(go.Bar(
                name='Cache Tokens',
                x=project_names,
                y=cache_tokens,
                marker_color=self.colors['yellow'],
                hovertemplate='<b>%{x}</b><br>Cache: %{y:,.0f}<extra></extra>'
            ))

        # Update layout
        fig.update_layout(
            title={
                'text': 'Token Usage by Project Type',
                'x': 0.5,
                'font': {'size': 24, 'color': 'white'}
            },
            xaxis_title='Project',
            yaxis_title='Tokens',
            font=dict(color='white', size=14),
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            height=600,
            barmode='stack',
            margin=dict(l=50, r=50, t=80, b=150),
            xaxis=dict(tickangle=-45)
        )

        # Update axes
        fig.update_yaxes(gridcolor='rgba(255,255,255,0.1)', tickformat=',.0f')
        fig.update_xaxes(gridcolor='rgba(255,255,255,0.1)')

        return fig.to_html(full_html=False, include_plotlyjs='cdn', div_id="token-chart")

    def generate_coding_patterns(self, projects_data: dict) -> str:
        """Generate insights about coding patterns and efficiency"""
        if not HAS_PLOTLY or not projects_data:
            return ""

        # Analyze project efficiency (tokens per session)
        efficiencies = []
        project_types = []
        session_counts = []

        for project, data in projects_data.items():
            if data.get('sessions', 0) > 0:
                efficiency = data.get('total_tokens', 0) / data.get('sessions', 1)
                efficiencies.append(efficiency)

                # Categorize project type
                name_lower = project.lower()
                if 'ai' in name_lower or 'ml' in name_lower:
                    project_types.append('AI/ML')
                elif 'web' in name_lower or 'frontend' in name_lower or 'backend' in name_lower:
                    project_types.append('Web Dev')
                elif 'test' in name_lower:
                    project_types.append('Testing')
                elif 'api' in name_lower:
                    project_types.append('API')
                else:
                    project_types.append('General')

                session_counts.append(data.get('sessions', 0))

        if not efficiencies:
            return ""

        # Create scatter plot
        fig = go.Figure()

        # Add scatter with different colors for project types
        unique_types = list(set(project_types))
        colors = [self.colors['primary'], self.colors['blue'], self.colors['purple'],
                 self.colors['orange'], self.colors['teal']]

        for i, proj_type in enumerate(unique_types):
            mask = [t == proj_type for t in project_types]
            fig.add_trace(go.Scatter(
                x=[session_counts[i] for i, m in enumerate(mask) if m],
                y=[efficiencies[i] for i, m in enumerate(mask) if m],
                mode='markers',
                name=proj_type,
                marker=dict(
                    size=12,
                    color=colors[i % len(colors)],
                    opacity=0.7
                ),
                text=[projects_data[k].get('total_tokens', 0) for k in projects_data.keys()
                      if project_types[list(projects_data.keys()).index(k)] == proj_type],
                hovertemplate='<b>%{text}</b><br>' +
                             'Sessions: %{x}<br>' +
                             'Tokens/Session: %{y:,.0f}<br>' +
                             'Type: ' + proj_type + '<extra></extra>'
            ))

        # Update layout
        fig.update_layout(
            title={
                'text': 'Coding Efficiency Analysis',
                'x': 0.5,
                'font': {'size': 24, 'color': 'white'}
            },
            xaxis_title='Number of Sessions',
            yaxis_title='Average Tokens per Session',
            font=dict(color='white', size=14),
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            height=600,
            margin=dict(l=50, r=50, t=80, b=50)
        )

        # Update axes
        fig.update_xaxes(gridcolor='rgba(255,255,255,0.1)', type='log')
        fig.update_yaxes(gridcolor='rgba(255,255,255,0.1)')

        return fig.to_html(full_html=False, include_plotlyjs='cdn', div_id="efficiency-chart")