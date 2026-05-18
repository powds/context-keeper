# ContextKeeper

**Never lose context when switching between tasks.**

ContextKeeper tracks your development context — what you're working on, why, and what you need to remember. It creates session snapshots that help you resume work quickly after interruptions.

## Features

- **Session Snapshots** — Save complete context of what you're working on
- **Task State Tracking** — Track what files, branches, and ideas are active
- **Quick Resume** — Restore context in seconds after a break
- **Context History** — Search and recall previous sessions
- **Interrupt Recovery** — Never lose your train of thought
- **Multi-Project Support** — Manage context across many projects

## Quick Start

```bash
# Save current context
python context_keeper.py --save --task "Fix login bug" --note "Check auth middleware"

# List saved contexts
python context_keeper.py --list

# Resume a context
python context_keeper.py --resume 1

# Search contexts
python context_keeper.py --search "login"

# Auto-snapshot on git checkout
python context_keeper.py --watch --auto-save
```

## How It Works

ContextKeeper captures:
- Current directory and git branch
- Recent file changes
- Active tasks and notes
- Stack of interrupted work

When you return, restore context with one command.

## Hermes Integration

```bash
# Via cron - auto-save context every 30 minutes
/hermes context-keeper --auto-save --interval 30

# Save specific context
/hermes context-keeper --save --task "Implement payment" --note "Use Stripe API"
```

## Documentation

See [docs/](docs/) for full documentation.