# Architecture

## Phase 3 Code Agent

The Phase 3 Code Agent is a modular subsystem for repository intelligence, file operations, search, refactoring, diffing, and context summarization.

### Components
- RepositoryIndexer: builds and caches a lightweight repository index.
- RepositoryFileOps: performs safe file operations with confirmation gating.
- RepositorySearchEngine: supports text, symbol, regex, and fuzzy search.
- RefactoringEngine: exposes lightweight refactoring helpers.
- DiffSystem: generates previews and summaries for textual changes.
- CodeAgentContext: builds a context summary for the AI engine.

### Design Principles
- Modular boundaries between indexing, operations, search, and refactoring.
- Confirmation-first behavior for destructive edits.
- Path validation to prevent traversal issues.
- Lightweight caching for repository metadata.

## Phase 4 Terminal Agent

The Phase 4 Terminal Agent provides a safe command-execution layer for the broader AI coding experience.

### Components
- TerminalAgent: executes commands with confirmation-based safety checks and output capture.
- ProcessManager: manages background jobs and job lifecycle operations.
- CommandResult and Job: model execution state and process metadata.

### Design Principles
- Confirmation-first behavior for risky commands.
- Structured logging and explicit exit-code handling.
- Working-directory validation to prevent unsafe execution paths.
- A clear separation between command execution, process management, and CLI integration.
