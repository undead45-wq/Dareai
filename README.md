# DareCode AI

DareCode AI is an open-source AI coding assistant designed for Android Termux first, while remaining compatible with Linux, Windows, and macOS. The project starts with a modular Python foundation for configuration, provider routing, and a CLI experience that can grow into a full multi-agent coding platform.

## Features

### Phase 1: Foundation ✅
- Project structure and setup
- Basic CLI framework

### Phase 2: AI Engine ✅
- Provider abstraction layer for OpenAI, DeepSeek, Nemotron, Claude, Gemini, and OpenRouter
- Secure API key management with masking and environment override support
- AI engine with model switching, task routing, retries, error handling, and streaming responses

### Phase 3: Code Agent ✅
- Repository indexing with caching and project metadata extraction
- Repository-wide text, symbol, regex, and fuzzy search
- Safe file operations with confirmation-gated create/edit/rename/delete workflows
- Lightweight refactoring helpers, diff previews, and context summaries
- CLI commands for indexing, search, explaining, summarizing, diffing, refactoring, and file editing

### Phase 4: Terminal Agent ✅
- Production-oriented terminal agent for safe command execution
- Permission-based execution with allow/deny handling and confirmation requirements for risky commands
- Background job execution, process monitoring, and basic lifecycle controls
- Command history and working-directory management
- CLI commands for run, shell, exec, jobs, history, pwd, and cd

### Phase 5: Model Context Protocol (MCP) 🚀
- Extensible MCP client and server framework
- Built-in MCP servers for:
  - File system operations
  - Git repository management
  - GitHub API integration
  - SQLite database operations
- MCP CLI commands for management:
  - `mcp list` - List available MCP servers
  - `mcp add` - Add a new MCP server configuration
  - `mcp remove` - Remove an MCP server configuration
  - `mcp enable` - Enable an MCP server
  - `mcp disable` - Disable an MCP server
  - `mcp doctor` - Check MCP system health

## Roadmap
- Skills and plugin marketplace foundation
- Multi-agent orchestration and UI enhancements
- Android/Termux-specific features such as clipboard, file picker, and notifications

## Quick Start

### Install dependencies

```bash
python -m pip install -e .
```

### Run the CLI

```bash
python -m dareai.cli status
python -m dareai.cli route "debug this issue"
python -m dareai.cli config --provider deepseek --api-key "your-key"
python -m dareai.cli generate "Explain this repository" --provider openai --model gpt-4o-mini
python -m dareai.cli stream "Summarize the architecture" --provider claude --model claude-3
```

### MCP Commands

```bash
# List available MCP servers
python -m dareai.cli mcp list

# Add a new filesystem MCP server
python -m dareai.cli mcp add myfs filesystem --config '{"allowed_paths": ["/home/user/projects"], "allow_writes": true}'

# Add a GitHub MCP server
python -m dareai.cli mcp add mygithub github --config '{"api_key": "ghp_your_token_here"}'

# Check MCP system health
python -m dareai.cli mcp doctor
```

### Run tests

```bash
python -m pytest -q
```

## Project Structure

```
Dareai/
├── dareai/                 # Main Python package
│   ├── cli.py              # CLI interface
│   ├── config.py           # Configuration management
│   ├── engine.py           # AI engine with provider routing
│   ├── logging.py          # Logging configuration
│   ├── code_agent/         # Code manipulation capabilities
│   │   ├── repository.py   # Repository indexing
│   │   ├── search.py       # Text/symbol/regex/fuzzy search
│   │   ├── operations.py   # File operations (create/edit/delete)
│   │   ├── refactor.py     # Refactoring helpers
│   │   └── context.py      # Context summarization
│   ├── mcp/                # Model Context Protocol implementation
│   │   ├── __init__.py     # MCP core abstractions
│   │   └── servers/        # MCP server implementations
│   │       ├── filesystem.py
│   │       ├── git.py
│   │       ├── github.py
│   │       └── sqlite.py
│   ├── terminal/           # Terminal agent for safe command execution
│   ├── providers/          # AI provider abstractions
│   └── __init__.py
├── pyproject.toml          # Project configuration
└── tests/                  # Unit tests
```

## License

MIT
