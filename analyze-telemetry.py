#!/usr/bin/env python3
"""
analyze-telemetry.py

Aggregate and analyze Claude Code telemetry logs from ~/.claude/telemetry.jsonl
Supports filtering by project, branch, date range, and generates reports in
Markdown or JSON format.

Usage:
    claude-analyze --report
    claude-analyze --json
    claude-analyze --branch main --days 7
    claude-analyze --project my-repo --format json
"""

import json
import sys
from pathlib import Path
from datetime import datetime, timedelta
from collections import defaultdict
from typing import List, Dict, Any
import argparse

try:
    import click
except ImportError:
    click = None


class TelemetryAnalyzer:
    def __init__(self, telemetry_file: str = None):
        if telemetry_file is None:
            telemetry_file = str(Path.home() / ".claude" / "telemetry.jsonl")
        
        self.telemetry_file = telemetry_file
        self.sessions = []
        self.load_sessions()
    
    def load_sessions(self):
        """Load all sessions from telemetry log."""
        if not Path(self.telemetry_file).exists():
            print(f"⚠️  Telemetry file not found: {self.telemetry_file}", file=sys.stderr)
            return
        
        try:
            with open(self.telemetry_file, 'r') as f:
                for line in f:
                    line = line.strip()
                    if line:
                        self.sessions.append(json.loads(line))
        except json.JSONDecodeError as e:
            print(f"❌ Error parsing telemetry file: {e}", file=sys.stderr)
    
    def filter_by_branch(self, branch: str) -> List[Dict]:
        """Filter sessions by branch."""
        return [s for s in self.sessions if s.get('branch') == branch]
    
    def filter_by_project(self, project: str) -> List[Dict]:
        """Filter sessions by project name."""
        return [s for s in self.sessions 
                if project.lower() in s.get('repo_path', '').lower() 
                or project.lower() in s.get('repo_url', '').lower()]
    
    def filter_by_days(self, days: int) -> List[Dict]:
        """Filter sessions from last N days."""
        cutoff = datetime.utcnow() - timedelta(days=days)
        return [s for s in self.sessions 
                if datetime.fromisoformat(s.get('timestamp', '').replace('Z', '+00:00')) > cutoff]
    
    def aggregate_by_project(self, sessions: List[Dict]) -> Dict[str, Any]:
        """Aggregate metrics by project."""
        projects = defaultdict(lambda: {
            'sessions': 0,
            'total_duration': 0,
            'files_touched': set(),
            'branches': set(),
            'models': defaultdict(int),
        })
        
        for session in sessions:
            repo = session.get('repo_path', 'unknown').split('/')[-1]
            projects[repo]['sessions'] += 1
            projects[repo]['total_duration'] += session.get('duration_seconds', 0)
            projects[repo]['branches'].add(session.get('branch', 'unknown'))
            
            for f in session.get('files_modified', []):
                projects[repo]['files_touched'].add(f)
            
            model = session.get('model', 'unknown')
            projects[repo]['models'][model] += 1
        
        # Convert sets to lists for serialization
        return {
            k: {
                'sessions': v['sessions'],
                'total_duration_seconds': v['total_duration'],
                'avg_duration_seconds': v['total_duration'] // max(1, v['sessions']),
                'branches': list(v['branches']),
                'files_touched': list(v['files_touched']),
                'top_files': sorted(list(v['files_touched']))[:5],
                'models': dict(v['models']),
            }
            for k, v in projects.items()
        }
    
    def aggregate_by_branch(self, sessions: List[Dict]) -> Dict[str, Any]:
        """Aggregate metrics by branch."""
        branches = defaultdict(lambda: {
            'sessions': 0,
            'total_duration': 0,
            'files_touched': set(),
            'last_commit': None,
            'models': defaultdict(int),
        })
        
        for session in sessions:
            branch = session.get('branch', 'unknown')
            branches[branch]['sessions'] += 1
            branches[branch]['total_duration'] += session.get('duration_seconds', 0)
            branches[branch]['last_commit'] = session.get('commit', 'unknown')
            
            for f in session.get('files_modified', []):
                branches[branch]['files_touched'].add(f)
            
            model = session.get('model', 'unknown')
            branches[branch]['models'][model] += 1
        
        return {
            k: {
                'sessions': v['sessions'],
                'total_duration_seconds': v['total_duration'],
                'avg_duration_seconds': v['total_duration'] // max(1, v['sessions']),
                'files_touched': list(v['files_touched']),
                'top_files': sorted(list(v['files_touched']))[:5],
                'last_commit': v['last_commit'],
                'models': dict(v['models']),
            }
            for k, v in branches.items()
        }
    
    def aggregate_by_file(self, sessions: List[Dict]) -> Dict[str, int]:
        """Count file touches across sessions."""
        files = defaultdict(int)
        for session in sessions:
            for f in session.get('files_modified', []):
                files[f] += 1
        
        return dict(sorted(files.items(), key=lambda x: x[1], reverse=True))
    
    def aggregate_models(self, sessions: List[Dict]) -> Dict[str, int]:
        """Aggregate model usage."""
        models = defaultdict(int)
        for session in sessions:
            model = session.get('model', 'unknown')
            models[model] += 1
        
        return dict(models)
    
    def generate_report(self, sessions: List[Dict] = None) -> str:
        """Generate a Markdown report."""
        if sessions is None:
            sessions = self.sessions
        
        if not sessions:
            return "No telemetry data available.\n"
        
        # Calculate summary
        total_duration = sum(s.get('duration_seconds', 0) for s in sessions)
        date_range = self._get_date_range(sessions)
        
        projects = self.aggregate_by_project(sessions)
        branches = self.aggregate_by_branch(sessions)
        files = self.aggregate_by_file(sessions)
        models = self.aggregate_models(sessions)
        
        # Build report
        report = f"""# Claude Code Stats Report

Generated: {datetime.utcnow().isoformat()}Z

## Summary

- **Total Sessions:** {len(sessions)}
- **Date Range:** {date_range}
- **Total Time:** {self._format_duration(total_duration)}
- **Primary Model:** {max(models, key=models.get) if models else 'unknown'}
- **Top Project:** {self._get_top_project(projects)}
- **Top Branch:** {self._get_top_branch(branches)}

## Projects

| Project | Sessions | Duration | Branches | Top Files |
|---------|----------|----------|----------|-----------|
"""
        
        for name, data in sorted(projects.items(), key=lambda x: x[1]['sessions'], reverse=True):
            duration_str = self._format_duration(data['total_duration_seconds'])
            top_files = ', '.join(data['top_files'][:3]) or 'N/A'
            report += f"| {name} | {data['sessions']} | {duration_str} | {len(data['branches'])} | {top_files} |\n"
        
        # Branches
        report += f"\n## Branches\n\n| Branch | Sessions | Duration | Files | Last Commit |\n|--------|----------|----------|-------|-------------|\n"
        for name, data in sorted(branches.items(), key=lambda x: x[1]['sessions'], reverse=True):
            duration_str = self._format_duration(data['total_duration_seconds'])
            report += f"| {name} | {data['sessions']} | {duration_str} | {len(data['files_touched'])} | `{data['last_commit'][:7]}` |\n"
        
        # Top Files
        report += f"\n## Most-Touched Files (Top 15)\n\n"
        for i, (fname, count) in enumerate(list(files.items())[:15], 1):
            report += f"{i}. `{fname}` — {count} touches\n"
        
        # Models
        report += f"\n## Model Usage\n\n| Model | Sessions | % |\n|-------|----------|---|\n"
        total = sum(models.values())
        for model, count in sorted(models.items(), key=lambda x: x[1], reverse=True):
            pct = (count / total * 100) if total else 0
            report += f"| {model} | {count} | {pct:.1f}% |\n"
        
        return report
    
    def generate_json(self, sessions: List[Dict] = None) -> Dict[str, Any]:
        """Generate a JSON report."""
        if sessions is None:
            sessions = self.sessions
        
        if not sessions:
            return {'error': 'No telemetry data available'}
        
        date_range = self._get_date_range(sessions)
        total_duration = sum(s.get('duration_seconds', 0) for s in sessions)
        projects = self.aggregate_by_project(sessions)
        branches = self.aggregate_by_branch(sessions)
        files = self.aggregate_by_file(sessions)
        models = self.aggregate_models(sessions)
        
        return {
            'report_generated_at': datetime.utcnow().isoformat() + 'Z',
            'summary': {
                'total_sessions': len(sessions),
                'date_range': date_range,
                'total_duration_seconds': total_duration,
                'primary_model': max(models, key=models.get) if models else 'unknown',
                'top_project': self._get_top_project(projects),
                'top_branch': self._get_top_branch(branches),
            },
            'projects': projects,
            'branches': branches,
            'files': dict(sorted(files.items(), key=lambda x: x[1], reverse=True)[:20]),
            'models': models,
        }
    
    # Helper methods
    def _format_duration(self, seconds: int) -> str:
        """Format seconds as human-readable duration."""
        if seconds < 60:
            return f"{seconds}s"
        elif seconds < 3600:
            return f"{seconds // 60}m {seconds % 60}s"
        else:
            hours = seconds // 3600
            minutes = (seconds % 3600) // 60
            return f"{hours}h {minutes}m"
    
    def _get_date_range(self, sessions: List[Dict]) -> str:
        """Extract date range from sessions."""
        if not sessions:
            return "N/A"
        
        dates = [s.get('timestamp', '').split('T')[0] for s in sessions]
        dates = sorted([d for d in dates if d])
        
        if dates:
            return f"{dates[0]} to {dates[-1]}"
        return "N/A"
    
    def _get_top_project(self, projects: Dict) -> str:
        """Get top project by session count."""
        if not projects:
            return 'unknown'
        return max(projects, key=lambda p: projects[p]['sessions'])
    
    def _get_top_branch(self, branches: Dict) -> str:
        """Get top branch by session count."""
        if not branches:
            return 'unknown'
        return max(branches, key=lambda b: branches[b]['sessions'])


def main():
    parser = argparse.ArgumentParser(
        description='Analyze Claude Code telemetry data'
    )
    parser.add_argument('--report', action='store_true', help='Generate Markdown report')
    parser.add_argument('--json', action='store_true', help='Generate JSON report')
    parser.add_argument('--branch', type=str, help='Filter by branch')
    parser.add_argument('--project', type=str, help='Filter by project')
    parser.add_argument('--days', type=int, help='Filter by last N days')
    parser.add_argument('--file', type=str, help='Telemetry file path')
    parser.add_argument('--format', type=str, choices=['markdown', 'json'], default='markdown')
    
    args = parser.parse_args()
    
    # Default to --report if no format specified
    if not args.report and not args.json:
        args.report = True
    
    # Initialize analyzer
    analyzer = TelemetryAnalyzer(args.file)
    
    # Apply filters
    sessions = analyzer.sessions
    if args.branch:
        sessions = analyzer.filter_by_branch(args.branch)
    if args.project:
        sessions = analyzer.filter_by_project(args.project)
    if args.days:
        sessions = analyzer.filter_by_days(args.days)
    
    # Generate output
    if args.json or args.format == 'json':
        output = analyzer.generate_json(sessions)
        print(json.dumps(output, indent=2))
    else:
        output = analyzer.generate_report(sessions)
        print(output)


if __name__ == '__main__':
    main()
