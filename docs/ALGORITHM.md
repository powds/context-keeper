# ContextKeeper Algorithm

This document explains how ContextKeeper tracks and manages development context.

## Overview

ContextKeeper uses a simple but effective approach:
1. **Capture** — Gather git info, task, notes when saving
2. **Store** — Persist to JSON file
3. **Search** — Full-text search across contexts
4. **Resume** — Restore and track usage

## Data Model

```json
{
  "id": 1,
  "task": "Fix login bug",
  "note": "Check auth middleware",
  "project": "captionhook",
  "branch": "feature/auth-fix",
  "files": ["app/middleware/auth.ts"],
  "tags": ["bugfix", "auth"],
  "created_at": "2026-05-18T20:30:00",
  "git_status": "modified: app/middleware/auth.ts",
  "working_directory": "/Users/powds/projects/captionhook",
  "resumed_count": 0,
  "resumed_at": null
}
```

## Git Integration

### Branch Detection

```python
def get_git_branch() -> Optional[str]:
    result = subprocess.run(['git', 'branch', '--show-current'], ...)
    return result.stdout.strip()  # e.g., "main", "feature/login"
```

### Status Summary

```python
def get_git_status() -> str:
    result = subprocess.run(['git', 'status', '--porcelain'], ...)
    # Parses output: " M file.ts" (modified), "??" (untracked)
    # Returns: "modified: file1.ts, file2.ts" or "clean"
```

### Recent Files

```python
def get_recent_files(count: int = 5) -> List[str]:
    result = subprocess.run(
        ['git', 'diff', '--name-only', 'HEAD~5..HEAD'], ...
    )
    # Returns last N files changed in last 5 commits
```

## Context Storage

### Storage Format

```python
{
  "contexts": [...],
  "updated_at": "2026-05-18T20:30:00"
}
```

### Storage Path

Default: `~/.context-keeper/contexts.json`

Configured via `--storage` flag or `config.yaml`.

### Operations

| Operation | Description |
|-----------|-------------|
| Create | Add new context, auto-increment ID |
| Read | Load all contexts, filter by project/tag |
| Update | Mark as resumed, increment count |
| Delete | Remove by ID, re-index |
| Clear | Delete all contexts |

## Search Algorithm

```python
def search_contexts(query: str) -> List[Dict]:
    for context in contexts:
        if query in task.lower(): match
        if query in note.lower(): match
        if query in tags: match
        if query in project.lower(): match
    return results
```

Search is case-insensitive, matches substrings.

## Resume Tracking

```python
def resume_context(context_id):
    context['resumed_at'] = now()
    context['resumed_count'] += 1
```

Tracks how many times each context is resumed.

## Auto-Save

Watch mode runs a loop:

```python
while True:
    save_context(
        task=f"Auto-save at {now:%H:%M}",
        note="Watch mode"
    )
    sleep(interval_minutes * 60)
```

## Limitations

- No encryption on storage (plain JSON)
- No sync across machines (local file only)
- Git integration requires git repository
- No conflict resolution for concurrent saves

## Future Enhancements

1. **Git hooks** — Auto-save on checkout, commit, etc.
2. **Cloud sync** — iCloud, Dropbox, or custom server
3. **Encryption** — Protect sensitive context
4. **Export/Import** — Share contexts between machines
5. **Duration tracking** — How long spent on each context