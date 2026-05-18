---
name: context-keeper
description: "Track development context. Save session snapshots, resume tasks after interruptions, never lose context."
version: 1.0.0
author: powds
license: MIT
metadata:
  context-keeper:
    tags: [productivity, developer-tools, task-management]
    homepage: https://github.com/powds/context-keeper
---

# ContextKeeper Skill

Never lose context when switching between tasks. ContextKeeper tracks what you're working on, why, and what you need to remember.

## Usage

### Save Context

```bash
# Save with task description
python context_keeper.py --save --task "Fix authentication bug" --note "Check JWT middleware"

# Save with tags
python context_keeper.py --save --task "API integration" --tags "backend,stripe" --note "Use PaymentIntent"

# Save with file focus
python context_keeper.py --save --task "Refactor database" --files "models/user.py,db/migrations/"
```

### List Contexts

```bash
# List all saved contexts
python context_keeper.py --list

# List with limit
python context_keeper.py --list --limit 10

# Filter by project
python context_keeper.py --list --project captionhook
```

### Resume Context

```bash
# Resume by ID
python context_keeper.py --resume 1

# Resume latest
python context_keeper.py --resume latest
```

### Search Contexts

```bash
# Search by keyword
python context_keeper.py --search "login"

# Search by tag
python context_keeper.py --search --tag "bugfix"
```

### Auto-Save

```bash
# Watch mode - auto-save every 30 minutes
python context_keeper.py --watch --interval 30

# Auto-save on git checkout
python context_keeper.py --watch --on-checkout
```

### Delete Context

```bash
# Delete old context
python context_keeper.py --delete 5

# Clear all
python context_keeper.py --clear
```

## Context Data Structure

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
  "working_directory": "/Users/powds/projects/captionhook"
}
```

## Configuration

Create `~/.context-keeper/config.yaml`:

```yaml
storage:
  path: ~/.context-keeper/contexts.json
  max_contexts: 100

auto_save:
  enabled: true
  interval_minutes: 30
  on_git_checkout: true

display:
  show_git_status: true
  show_branch: true
  color: true
```

## Files

```
context-keeper/
├── SKILL.md              # This file
├── context_keeper.py      # Main script
├── requirements.txt       # Dependencies
├── config.yaml            # Default config
├── docs/
│   ├── ALGORITHM.md      # How context tracking works
│   └── SESSION.md        # Session log
└── README.md             # Project overview
```