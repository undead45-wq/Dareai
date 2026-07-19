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

## Phase 5 Model Context Protocol (MCP)

The Phase 5 MCP implementation provides a standardized way for AI models to interact with external tools and services through a common interface.

### Components
- MCPClient: Manages connections to MCP servers and routes requests.
- MCPServer: Abstract base class for all MCP servers.
- Specific MCP Servers: Implementations for various services:
  - FilesystemMCPServer: File system operations (read, write, list, etc.)
  - GitMCPServer: Git repository operations (status, log, diff, etc.)
  - GitHubMCPServer: GitHub API operations (repository management, issues, etc.)
  - SQLiteMCPServer: SQLite database operations (query, execute, etc.)

### Design Principles
- Standardized interface for AI-to-tool communication
- Security through configurable access controls
- Extensibility for adding new service integrations
- Async/await compatibility for efficient I/O operations
- Comprehensive error handling and reporting

### MCP Communication Flow
1. AI engine sends a request to the MCP client
2. MCP client routes the request to the appropriate MCP server
3. MCP server executes the requested capability
4. MCP server returns results to the MCP client
5. MCP client returns results to the AI engine

### Security Considerations
- Path validation for filesystem access
- Configurable access restrictions per server
- Authentication credentials handled through secure configuration
- Sandboxed execution where applicable
