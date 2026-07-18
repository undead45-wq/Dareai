# DareCode AI

DareCode AI is an open-source AI coding assistant designed for Android Termux first, while remaining compatible with Linux, Windows, and macOS. The project starts with a modular Python foundation for configuration, provider routing, and a CLI experience that can grow into a full multi-agent coding platform.

## Goals
- Build a powerful, extensible coding agent for mobile and desktop environments.
- Support multiple AI providers through a provider abstraction layer.
- Keep the architecture modular, typed, and production-friendly from day one.
- Provide a clean foundation for plugins, MCP support, skills, and multi-agent collaboration.

## Current Foundation
- Python package structure under [dareai](dareai)
- JSON-backed configuration with provider and API key management
- Secure API key storage with masked secrets and environment override support
- Provider abstraction layer for OpenAI, DeepSeek, Nemotron, Claude, Gemini, and OpenRouter
- AI engine with model switching, task routing, retries, error handling, and streaming responses
- CLI commands for status, routing, configuration, generation, and streaming
- Unit tests covering configuration, routing, streaming, retries, and masking behavior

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

### Run tests

```bash
python -m pytest -q
```

## Phase 2 Delivered
- Provider abstraction layer for OpenAI, DeepSeek, Nemotron, Claude, Gemini, and OpenRouter
- Secure API key management with masking and environment overrides
- Streaming responses and model switching through the CLI and engine
- Automatic task routing plus retry/error handling for resilient generation

## Phase 3 Delivered
- Repository indexing with caching and project metadata extraction
- Repository-wide text, symbol, regex, and fuzzy search
- Safe file operations with confirmation-gated create/edit/rename/delete workflows
- Lightweight refactoring helpers, diff previews, and context summaries
- CLI commands for indexing, search, explaining, summarizing, diffing, refactoring, and file editing

## Phase 4 Delivered
- A production-oriented Terminal Agent for safe command execution
- Permission-based execution with allow/deny handling and confirmation requirements for risky commands
- Background job execution, process monitoring, and basic lifecycle controls
- Command history and working-directory management
- CLI commands for run, shell, exec, jobs, history, pwd, and cd

## Verification
- Automated tests: `python -m pytest -q`
- Result: 21 passed in 0.09s

## Roadmap
- MCP client and server support
- Skills and plugin marketplace foundation
- Multi-agent orchestration and UI enhancements
- Android/Termux-specific features such as clipboard, file picker, and notifications
