#!/usr/bin/env python3
"""
ContextKeeper - Development Context Tracker

Save, search, and resume development context.
Never lose your train of thought when switching tasks.
"""

import argparse
import json
import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

# === STORAGE ===

DEFAULT_STORAGE_PATH = os.path.expanduser("~/.context-keeper/contexts.json")

def load_contexts(storage_path: str = DEFAULT_STORAGE_PATH) -> List[Dict]:
    """Load all saved contexts."""
    if not os.path.exists(storage_path):
        return []

    try:
        with open(storage_path, 'r') as f:
            data = json.load(f)
            return data.get('contexts', [])
    except (json.JSONDecodeError, IOError):
        return []

def save_contexts(contexts: List[Dict], storage_path: str = DEFAULT_STORAGE_PATH) -> bool:
    """Save all contexts to storage."""
    try:
        os.makedirs(os.path.dirname(storage_path) or '.', exist_ok=True)
        with open(storage_path, 'w') as f:
            json.dump({'contexts': contexts, 'updated_at': datetime.now().isoformat()}, f, indent=2)
        return True
    except Exception as e:
        print(f"Error saving contexts: {e}")
        return False

# === GIT INTEGRATION ===

def get_git_branch() -> Optional[str]:
    """Get current git branch."""
    try:
        result = subprocess.run(['git', 'branch', '--show-current'], capture_output=True, text=True, timeout=5)
        if result.returncode == 0:
            return result.stdout.strip()
    except Exception:
        pass
    return None

def get_git_status() -> str:
    """Get git status summary."""
    try:
        result = subprocess.run(['git', 'status', '--porcelain'], capture_output=True, text=True, timeout=5)
        if result.returncode == 0:
            lines = result.stdout.strip().split('\n')
            modified = [l for l in lines if l.startswith(' M') or l.startswith('??')]
            if modified:
                return f"modified: {', '.join([l[3:] for l in modified[:5]])}"
            return "clean"
    except Exception:
        pass
    return "unknown"

def get_recent_files(count: int = 5) -> List[str]:
    """Get recently modified files."""
    try:
        result = subprocess.run(
            ['git', 'diff', '--name-only', 'HEAD~5..HEAD'],
            capture_output=True, text=True, timeout=5
        )
        if result.returncode == 0:
            files = result.stdout.strip().split('\n')
            return [f for f in files if f][:count]
    except Exception:
        pass
    return []

# === CONTEXT MANAGEMENT ===

def create_context(
    task: str,
    note: str = "",
    project: str = None,
    tags: List[str] = None,
    files: List[str] = None,
    storage_path: str = DEFAULT_STORAGE_PATH
) -> Dict:
    """Create a new context snapshot."""
    contexts = load_contexts(storage_path)

    # Get current git info
    branch = get_git_branch()
    git_status = get_git_status()
    recent_files = get_recent_files()

    # Auto-detect project from git
    if not project:
        try:
            result = subprocess.run(
                ['git', 'rev-parse', '--show-toplevel'],
                capture_output=True, text=True, timeout=5
            )
            if result.returncode == 0:
                project = os.path.basename(result.stdout.strip())
        except Exception:
            pass

    context = {
        'id': len(contexts) + 1,
        'task': task,
        'note': note,
        'project': project or 'unknown',
        'branch': branch,
        'git_status': git_status,
        'files': files or recent_files,
        'tags': tags or [],
        'created_at': datetime.now().isoformat(),
        'working_directory': os.getcwd()
    }

    contexts.append(context)
    save_contexts(contexts, storage_path)

    return context

def list_contexts(
    storage_path: str = DEFAULT_STORAGE_PATH,
    limit: int = 20,
    project: str = None,
    tag: str = None
) -> List[Dict]:
    """List saved contexts with optional filters."""
    contexts = load_contexts(storage_path)

    # Sort by created_at descending
    contexts.sort(key=lambda x: x.get('created_at', ''), reverse=True)

    # Apply filters
    if project:
        contexts = [c for c in contexts if c.get('project') == project]
    if tag:
        contexts = [c for c in contexts if tag in c.get('tags', [])]

    return contexts[:limit]

def get_context(context_id: int, storage_path: str = DEFAULT_STORAGE_PATH) -> Optional[Dict]:
    """Get a specific context by ID."""
    contexts = load_contexts(storage_path)
    for c in contexts:
        if c.get('id') == context_id:
            return c
    return None

def resume_context(context_id: int, storage_path: str = DEFAULT_STORAGE_PATH) -> Optional[Dict]:
    """Mark a context as resumed."""
    context = get_context(context_id, storage_path)
    if context:
        context['resumed_at'] = datetime.now().isoformat()
        context['resumed_count'] = context.get('resumed_count', 0) + 1
        contexts = load_contexts(storage_path)
        for i, c in enumerate(contexts):
            if c.get('id') == context_id:
                contexts[i] = context
                break
        save_contexts(contexts, storage_path)
    return context

def delete_context(context_id: int, storage_path: str = DEFAULT_STORAGE_PATH) -> bool:
    """Delete a context by ID."""
    contexts = load_contexts(storage_path)
    new_contexts = [c for c in contexts if c.get('id') != context_id]
    if len(new_contexts) < len(contexts):
        save_contexts(new_contexts, storage_path)
        return True
    return False

def clear_contexts(storage_path: str = DEFAULT_STORAGE_PATH) -> bool:
    """Clear all contexts."""
    return save_contexts([], storage_path)

def search_contexts(query: str, storage_path: str = DEFAULT_STORAGE_PATH) -> List[Dict]:
    """Search contexts by task, note, or tags."""
    contexts = load_contexts(storage_path)
    query_lower = query.lower()

    results = []
    for c in contexts:
        # Search in task, note, tags
        if query_lower in c.get('task', '').lower():
            results.append(c)
        elif query_lower in c.get('note', '').lower():
            results.append(c)
        elif any(query_lower in tag.lower() for tag in c.get('tags', [])):
            results.append(c)
        elif query_lower in c.get('project', '').lower():
            results.append(c)

    return results

# === OUTPUT FORMATTING ===

def format_context_list(contexts: List[Dict]) -> str:
    """Format list of contexts for display."""
    if not contexts:
        return "No contexts saved yet."

    lines = []
    for c in contexts:
        created = c.get('created_at', '')[:16]  # YYYY-MM-DDTHH:MM
        task = c.get('task', 'Untitled')
        project = c.get('project', 'unknown')
        branch = c.get('branch', '')
        tags = c.get('tags', [])

        lines.append(f"[{c.get('id')}] {created} | {project}")
        lines.append(f"    Task: {task}")
        if branch:
            lines.append(f"    Branch: {branch}")
        if tags:
            lines.append(f"    Tags: {', '.join(tags)}")
        if c.get('resumed_count', 0) > 0:
            lines.append(f"    Resumed: {c['resumed_count']}x")
        lines.append("")

    return '\n'.join(lines)

def format_context_detail(context: Dict) -> str:
    """Format a single context for detailed view."""
    if not context:
        return "Context not found."

    lines = [
        "=" * 50,
        f"Context #{context.get('id')}",
        "=" * 50,
        f"Task: {context.get('task')}",
        f"Project: {context.get('project')}",
        f"Branch: {context.get('branch')}",
        "",
        f"Note: {context.get('note') or '(none)'}",
        "",
        f"Created: {context.get('created_at', '')}",
    ]

    if context.get('files'):
        lines.append(f"Files: {', '.join(context['files'][:10])}")

    if context.get('tags'):
        lines.append(f"Tags: {', '.join(context['tags'])}")

    lines.append(f"Git Status: {context.get('git_status', 'unknown')}")
    lines.append(f"Directory: {context.get('working_directory', 'unknown')}")

    if context.get('resumed_count', 0) > 0:
        lines.append(f"Resumed: {context['resumed_count']}x")
        lines.append(f"Last resumed: {context.get('resumed_at', '')}")

    lines.append("=" * 50)

    return '\n'.join(lines)

def format_resume(context: Dict) -> str:
    """Format context for resume with all details."""
    lines = [
        "🔄 Context Resumed",
        "━━━━━━━━━━━━━━━━━━━━━━",
        f"Task: **{context.get('task')}**",
        f"Project: {context.get('project')}",
        f"Branch: `{context.get('branch')}`",
        "",
    ]

    if context.get('note'):
        lines.append(f"Note: {context['note']}")

    if context.get('files'):
        lines.append(f"Files: {', '.join(context['files'][:5])}")

    if context.get('tags'):
        lines.append(f"Tags: {', '.join(context['tags'])}")

    lines.append("")
    lines.append(f"Directory: `{context.get('working_directory')}`")

    return '\n'.join(lines)

# === AUTO-SAVE ===

def auto_save_context(
    task: str,
    note: str = "",
    storage_path: str = DEFAULT_STORAGE_PATH
) -> Dict:
    """Automatically save context (for watch mode)."""
    return create_context(task, note, storage_path=storage_path)

# === MAIN ===

def main():
    parser = argparse.ArgumentParser(description='ContextKeeper - Development Context Tracker')
    parser.add_argument('--save', action='store_true', help='Save current context')
    parser.add_argument('--task', '-t', help='Task description')
    parser.add_argument('--note', '-n', help='Additional notes')
    parser.add_argument('--tags', help='Comma-separated tags')
    parser.add_argument('--files', help='Comma-separated file paths')
    parser.add_argument('--project', '-p', help='Project name')

    parser.add_argument('--list', '-l', action='store_true', help='List saved contexts')
    parser.add_argument('--limit', type=int, default=20, help='Max contexts to show')
    parser.add_argument('--filter-project', help='Filter by project')
    parser.add_argument('--filter-tag', help='Filter by tag')

    parser.add_argument('--resume', metavar='ID', help='Resume a context (ID or "latest")')
    parser.add_argument('--search', help='Search contexts')

    parser.add_argument('--delete', type=int, metavar='ID', help='Delete a context')
    parser.add_argument('--clear', action='store_true', help='Clear all contexts')

    parser.add_argument('--watch', action='store_true', help='Watch mode (auto-save)')
    parser.add_argument('--interval', type=int, default=30, help='Auto-save interval in minutes')

    parser.add_argument('--storage', default=DEFAULT_STORAGE_PATH, help='Storage path')
    parser.add_argument('--json', action='store_true', help='Output as JSON')

    args = parser.parse_args()

    # Save context
    if args.save:
        tags = [t.strip() for t in args.tags.split(',')] if args.tags else None
        files = [f.strip() for f in args.files.split(',')] if args.files else None

        context = create_context(
            task=args.task or "Untitled task",
            note=args.note or "",
            project=args.project,
            tags=tags,
            files=files,
            storage_path=args.storage
        )

        if args.json:
            print(json.dumps(context, indent=2))
        else:
            print(f"Context saved (ID: {context['id']})")
            print(f"Task: {context['task']}")
            print(f"Project: {context['project']}")
        return

    # List contexts
    if args.list:
        contexts = list_contexts(
            storage_path=args.storage,
            limit=args.limit,
            project=args.filter_project,
            tag=args.filter_tag
        )

        if args.json:
            print(json.dumps(contexts, indent=2))
        else:
            print(format_context_list(contexts))
        return

    # Resume context
    if args.resume:
        if args.resume == 'latest':
            contexts = list_contexts(storage_path=args.storage, limit=1)
            if contexts:
                context_id = contexts[0]['id']
            else:
                print("No contexts to resume")
                return
        else:
            context_id = int(args.resume)

        context = resume_context(context_id, storage_path=args.storage)
        if context:
            if args.json:
                print(json.dumps(context, indent=2))
            else:
                print(format_resume(context))
        else:
            print(f"Context #{context_id} not found")
        return

    # Search contexts
    if args.search:
        results = search_contexts(args.search, storage_path=args.storage)
        if args.json:
            print(json.dumps(results, indent=2))
        else:
            print(format_context_list(results))
        return

    # Delete context
    if args.delete:
        if delete_context(args.delete, storage_path=args.storage):
            print(f"Context #{args.delete} deleted")
        else:
            print(f"Context #{args.delete} not found")
        return

    # Clear all
    if args.clear:
        confirm = input("Clear all contexts? (y/N): ")
        if confirm.lower() == 'y':
            clear_contexts(storage_path=args.storage)
            print("All contexts cleared")
        return

    # Watch mode
    if args.watch:
        print(f"Watch mode started (auto-save every {args.interval} minutes)")
        print("Press Ctrl+C to stop")
        try:
            import time
            while True:
                context = auto_save_context(
                    task=f"Auto-save at {datetime.now().strftime('%H:%M')}",
                    note="Watch mode auto-save",
                    storage_path=args.storage
                )
                print(f"Auto-saved: {context['id']}")
                time.sleep(args.interval * 60)
        except KeyboardInterrupt:
            print("\nWatch mode stopped")
        return

    # Default: show help
    parser.print_help()

if __name__ == '__main__':
    main()