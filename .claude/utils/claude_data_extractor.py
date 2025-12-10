#!/usr/bin/env python3
"""
Utilities for extracting comprehensive data from Claude's ~/.claude directory
"""

import json
import os
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Tuple
import glob

class ClaudeDataExtractor:
    """Extracts comprehensive usage data from Claude's storage directories"""

    def __init__(self, claude_dir: str = None):
        self.claude_dir = Path(claude_dir or Path.home() / ".claude")
        self.projects_dir = self.claude_dir / "projects"
        self.history_file = self.claude_dir / "history.jsonl"

    def get_all_project_sessions(self) -> List[Dict]:
        """Extract all unique sessions from project directories"""
        # Group messages by sessionId
        sessions_by_id = {}

        if not self.projects_dir.exists():
            return []

        # Iterate through all project directories
        for project_dir in self.projects_dir.iterdir():
            if not project_dir.is_dir():
                continue

            project_name = project_dir.name

            # Find all .jsonl files in the project directory
            for jsonl_file in project_dir.glob("*.jsonl"):
                try:
                    with open(jsonl_file, 'r', encoding='utf-8') as f:
                        for line_num, line in enumerate(f, 1):
                            if not line.strip():
                                continue
                            try:
                                message = json.loads(line)
                                session_id = message.get('sessionId')

                                if not session_id:
                                    continue

                                # Create or update session
                                if session_id not in sessions_by_id:
                                    # Initialize session with first message data
                                    sessions_by_id[session_id] = {
                                        'sessionId': session_id,
                                        'project_path': project_name,
                                        'project_file': jsonl_file.name,
                                        'messages': [],
                                        'total_input_tokens': 0,
                                        'total_output_tokens': 0,
                                        'total_cache_tokens': 0,
                                        'models': set(),
                                        'start_time': None,
                                        'end_time': None,
                                        'gitBranch': message.get('gitBranch'),
                                        'cwd': message.get('cwd')
                                    }

                                session = sessions_by_id[session_id]

                                # Add message
                                session['messages'].append(message)

                                # Extract token usage from message
                                if 'message' in message and 'usage' in message['message']:
                                    usage = message['message']['usage']
                                    # Add tokens based on message role
                                    if message.get('type') == 'user':
                                        session['total_input_tokens'] += usage.get('input_tokens', 0)
                                        session['total_cache_tokens'] += usage.get('cache_read_input_tokens', 0)
                                    elif message.get('type') == 'assistant':
                                        session['total_output_tokens'] += usage.get('output_tokens', 0)

                                # Track models
                                if 'model' in message:
                                    session['models'].add(message['model'])

                                # Track timestamps
                                timestamp = message.get('timestamp')
                                if timestamp:
                                    if not session['start_time']:
                                        session['start_time'] = timestamp
                                    session['end_time'] = timestamp

                            except json.JSONDecodeError:
                                continue
                except Exception as e:
                    print(f"Warning: Could not read {jsonl_file}: {e}")

        # Convert sessions_by_id to list and clean up
        sessions = []
        for session_id, session_data in sessions_by_id.items():
            # Convert sets to lists for JSON serialization
            session_data['models'] = list(session_data['models'])

            # Add computed fields
            session_data['total_tokens'] = session_data['total_input_tokens'] + session_data['total_output_tokens']
            session_data['message_count'] = len(session_data['messages'])

            # Remove the raw messages to save memory
            del session_data['messages']

            sessions.append(session_data)

        return sessions

    def extract_token_usage(self, session: Dict) -> Tuple[int, int, int]:
        """Extract input, output, and cache tokens from a session"""
        input_tokens = 0
        output_tokens = 0
        cache_tokens = 0

        # Check for usage in message
        if 'message' in session and 'usage' in session['message']:
            usage = session['message']['usage']
            input_tokens = usage.get('input_tokens', 0)
            output_tokens = usage.get('output_tokens', 0)
            cache_tokens = usage.get('cache_read_input_tokens', 0)

        # Also check for top-level usage
        if 'usage' in session:
            usage = session['usage']
            input_tokens = max(input_tokens, usage.get('input_tokens', 0))
            output_tokens = max(output_tokens, usage.get('output_tokens', 0))
            cache_tokens = max(cache_tokens, usage.get('cache_read_input_tokens', 0))

        return input_tokens, output_tokens, cache_tokens

    def get_model_info(self, session: Dict) -> str:
        """Extract model information from session"""
        if 'message' in session and 'model' in session['message']:
            return session['message']['model']
        return "unknown"

    def get_session_duration(self, session: Dict) -> float:
        """Estimate session duration in minutes (approximation)"""
        # Rough estimate based on token count
        # Assuming ~100 tokens per minute of interaction
        input_tokens, output_tokens, _ = self.extract_token_usage(session)
        total_tokens = input_tokens + output_tokens
        return total_tokens / 100.0 if total_tokens > 0 else 0.1

    def get_project_summary(self) -> Dict[str, Any]:
        """Get comprehensive summary of all projects"""
        sessions = self.get_all_project_sessions()

        summary = {
            'total_sessions': len(sessions),
            'projects': {},
            'models': {},
            'total_tokens': {
                'input': 0,
                'output': 0,
                'cache': 0,
                'total': 0
            },
            'languages': {},
            'time_distribution': {},
            'agent_usage': {}
        }

        for session in sessions:
            # Project analysis
            project = session.get('project_path', 'Unknown')
            if project not in summary['projects']:
                summary['projects'][project] = {
                    'sessions': 0,
                    'tokens': {'input': 0, 'output': 0, 'cache': 0, 'total': 0},
                    'models': set(),
                    'languages': set(),
                    'duration': 0,
                    'first_seen': session.get('timestamp'),
                    'last_seen': session.get('timestamp')
                }

            proj_data = summary['projects'][project]
            proj_data['sessions'] += 1

            # Token analysis - now using pre-computed values
            input_t = session.get('total_input_tokens', 0)
            output_t = session.get('total_output_tokens', 0)
            cache_t = session.get('total_cache_tokens', 0)
            total_t = session.get('total_tokens', 0)

            proj_data['tokens']['input'] += input_t
            proj_data['tokens']['output'] += output_t
            proj_data['tokens']['cache'] += cache_t
            proj_data['tokens']['total'] += total_t

            summary['total_tokens']['input'] += input_t
            summary['total_tokens']['output'] += output_t
            summary['total_tokens']['cache'] += cache_t
            summary['total_tokens']['total'] += total_t

            # Model analysis - now using pre-computed list
            models = session.get('models', [])
            for model in models:
                summary['models'][model] = summary['models'].get(model, 0) + 1
                proj_data['models'].add(model)

            # Language detection (from files or code patterns)
            if 'cwd' in session:
                # Look for language indicators in working directory
                cwd = session['cwd']
                if '.py' in str(session) or 'python' in str(session).lower():
                    lang = 'python'
                elif '.js' in str(session) or 'javascript' in str(session).lower():
                    lang = 'javascript'
                elif '.ts' in str(session) or 'typescript' in str(session).lower():
                    lang = 'typescript'
                else:
                    lang = 'other'

                summary['languages'][lang] = summary['languages'].get(lang, 0) + 1
                proj_data['languages'].add(lang)

            # Agent analysis
            if 'agentId' in session:
                agent = session['agentId']
                summary['agent_usage'][agent] = summary['agent_usage'].get(agent, 0) + 1

            # Duration - now based on message count instead of estimation
            duration = session.get('message_count', 1) * 0.5  # Assume 30 seconds per message
            proj_data['duration'] += duration

            # Update timestamps
            start_time = session.get('start_time')
            end_time = session.get('end_time')
            if start_time:
                if proj_data['first_seen'] is None or start_time < proj_data['first_seen']:
                    proj_data['first_seen'] = start_time
            if end_time:
                if proj_data['last_seen'] is None or end_time > proj_data['last_seen']:
                    proj_data['last_seen'] = end_time

        # Convert sets to lists for JSON serialization
        for proj_data in summary['projects'].values():
            proj_data['models'] = list(proj_data['models'])
            proj_data['languages'] = list(proj_data['languages'])

        return summary

    def get_daily_activity(self) -> Dict[str, int]:
        """Get daily activity counts"""
        sessions = self.get_all_project_sessions()
        daily_counts = {}

        for session in sessions:
            timestamp = session.get('start_time') or session.get('end_time')
            if timestamp:
                # Parse ISO 8601 timestamp
                try:
                    if isinstance(timestamp, str):
                        date = datetime.fromisoformat(timestamp.replace('Z', '+00:00')).date()
                    else:
                        # Handle milliseconds timestamp
                        date = datetime.fromtimestamp(timestamp / 1000).date()
                    date_str = str(date)
                    daily_counts[date_str] = daily_counts.get(date_str, 0) + 1
                except:
                    continue

        return daily_counts