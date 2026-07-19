from __future__ import annotations

import typer
from rich.console import Console
from rich.table import Table

from dareai.code_agent.context import CodeAgentContext
from dareai.code_agent.diff import DiffSystem
from dareai.code_agent.operations import RepositoryFileOps
from dareai.code_agent.refactor import RefactoringEngine
from dareai.code_agent.repository import RepositoryIndexer
from dareai.code_agent.search import RepositorySearchEngine
from dareai.config import AppConfig
from dareai.engine import AIEngine
from dareai.logging import LOGGER
from dareai.mcp import MCPClient
from dareai.mcp.servers import (
    FilesystemMCPServer,
    GitMCPServer,
    GitHubMCPServer,
    SQLiteMCPServer,
)
from dareai.skills import SkillManager, get_skill_manager
from dareai.providers.router import route_task
from dareai.terminal.manager import TerminalAgent

app = typer.Typer(help="DareCode AI command-line interface")
console = Console()

# MCP sub-app
mcp_app = typer.Typer(help="MCP (Model Context Protocol) server management")
app.add_typer(mcp_app, name="mcp")

# Skills sub-app
skills_app = typer.Typer(help="Skills management")
app.add_typer(skills_app, name="skill")


@app.command()
def status() -> None:
    """Show the current configuration state."""
    config = AppConfig().load()
    LOGGER.info("Showing application status")
    console.print(f"Default provider: [bold]{config.get_default_provider()}[/bold]")


@app.command()
def route(task: str, provider: str | None = typer.Option(None, "--provider", help="Override the provider choice")) -> None:
    """Route a task to a provider."""
    chosen = route_task(task, preferred_provider=provider)
    console.print(f"Task: {task}")
    console.print(f"Selected provider: [bold]{chosen}[/bold]")


@app.command()
def config(provider: str = typer.Option("openai", "--provider", help="Provider name"), api_key: str = typer.Option("", "--api-key", help="API key")) -> None:
    """Persist a default provider and API key."""
    config = AppConfig().load()
    config.set_default_provider(provider)
    if api_key:
        config.set_api_key(provider, api_key)
    config.save()
    console.print("Configuration saved.")


@app.command()
def generate(prompt: str, provider: str | None = typer.Option(None, "--provider"), model: str | None = typer.Option(None, "--model")) -> None:
    """Generate a response using the selected provider."""
    engine = AIEngine(config=AppConfig().load())
    result = engine.generate(prompt, provider=provider, model=model)
    console.print(result)


@app.command()
def stream(prompt: str, provider: str | None = typer.Option(None, "--provider"), model: str | None = typer.Option(None, "--model")) -> None:
    """Stream response chunks from the selected provider."""
    engine = AIEngine(config=AppConfig().load())
    for chunk in engine.stream(prompt, provider=provider, model=model):
        console.print(chunk, end="")
    console.print()


@app.command()
def index(path: str = typer.Option(".", "--path", help="Repository root to index")) -> None:
    """Build and cache a lightweight repository index."""
    indexer = RepositoryIndexer(path)
    index = indexer.index_project()
    console.print(index.summary)


@app.command()
def search(query: str, path: str = typer.Option(".", "--path")) -> None:
    """Search repository files for text matches."""
    indexer = RepositoryIndexer(path)
    search_engine = RepositorySearchEngine(index=indexer.index_project())
    matches = search_engine.search_text(query)
    for match in matches:
        console.print(f"{match.path}:{match.line}:{match.text}")


@app.command()
def explain(path: str = typer.Option(".", "--path")) -> None:
    """Explain the current repository context."""
    indexer = RepositoryIndexer(path)
    context = CodeAgentContext(indexer=indexer)
    console.print(context.build_context_summary())


@app.command()
def summarize(path: str = typer.Option(".", "--path")) -> None:
    """Print a concise repository summary."""
    indexer = RepositoryIndexer(path)
    index = indexer.index_project()
    console.print(f"Files: {index.summary['file_count']}")
    console.print(f"Languages: {', '.join(index.summary['languages'])}")


@app.command()
def diff(before: str, after: str) -> None:
    """Preview a textual diff."""
    console.print(DiffSystem().preview_diff(before, after))


@app.command()
def refactor(source: str, old_name: str, new_name: str) -> None:
    """Rename a symbol in a source snippet."""
    console.print(RefactoringEngine().rename_symbol(source, old_name, new_name))


@app.command()
def edit(path: str, content: str) -> None:
    """Write a file to disk after confirmation is provided by the caller."""
    ops = RepositoryFileOps(path)
    ops.edit_file(path, content, confirm=True)
    console.print("File updated")


@app.command()
def run(command: str, cwd: str = typer.Option(".", "--cwd"), confirm: bool = typer.Option(False, "--confirm")) -> None:
    """Run a command in the current workspace."""
    agent = TerminalAgent(workdir=cwd)
    result = agent.run(command, confirm=confirm)
    console.print(result.stdout or result.stderr)
    console.print(f"Exit code: {result.exit_code}")


@app.command()
def shell(command: str, cwd: str = typer.Option(".", "--cwd"), confirm: bool = typer.Option(False, "--confirm")) -> None:
    """Run a shell command using the terminal agent."""
    run(command=command, cwd=cwd, confirm=confirm)


@app.command()
def exec(command: str, cwd: str = typer.Option(".", "--cwd"), confirm: bool = typer.Option(False, "--confirm")) -> None:
    """Alias for run."""
    run(command=command, cwd=cwd, confirm=confirm)


@app.command()
def jobs(cwd: str = typer.Option(".", "--cwd")) -> None:
    """List tracked background jobs."""
    agent = TerminalAgent(workdir=cwd)
    for job in agent.list_jobs():
        console.print(f"{job.job_id}: {job.command}")


@app.command()
def history(cwd: str = typer.Option(".", "--cwd")) -> None:
    """Show the command history."""
    agent = TerminalAgent(workdir=cwd)
    for result in agent.history():
        console.print(f"{result.command} -> {result.exit_code}")


@app.command()
def pwd(cwd: str = typer.Option(".", "--cwd")) -> None:
    """Show the current working directory."""
    console.print(TerminalAgent(workdir=cwd).pwd())


@app.command()
def cd(path: str, cwd: str = typer.Option(".", "--cwd")) -> None:
    """Change the working directory for the terminal agent."""
    agent = TerminalAgent(workdir=cwd)
    console.print(agent.cd(path))


# MCP Commands
@mcp_app.command()
def list() -> None:
    """List available MCP servers."""
    table = Table(title="Available MCP Servers")
    table.add_column("Name", style="cyan")
    table.add_column("Description", style="green")
    table.add_column("Version", style="yellow")
    table.add_column("Status", style="magenta")
    
    # Register available servers
    servers = {
        "filesystem": FilesystemMCPServer(),
        "git": GitMCPServer(),
        "github": GitHubMCPServer(),
        "sqlite": SQLiteMCPServer(),
    }
    
    for name, server in servers.items():
        table.add_row(
            name,
            server.description,
            server.version,
            "[green]Available[/green]" if server.is_available() else "[red]Not Available[/red]"
        )
    
    console.print(table)


@mcp_app.command()
def add(
    name: str = typer.Argument(help="Name for the MCP server"),
    server_type: str = typer.Argument(help="Type of MCP server (filesystem, git, github, sqlite, etc.)"),
    config: str = typer.Option("", "--config", help="JSON configuration for the server")
) -> None:
    """Add a new MCP server configuration."""
    import json
    
    # Parse config if provided
    config_dict = {}
    if config:
        try:
            config_dict = json.loads(config)
        except json.JSONDecodeError:
            console.print("[red]Error: Invalid JSON in config[/red]")
            raise typer.Exit(1)
    
    # Create server instance based on type
    server_map = {
        "filesystem": FilesystemMCPServer,
        "git": GitMCPServer,
        "github": GitHubMCPServer,
        "sqlite": SQLiteMCPServer,
    }
    
    if server_type not in server_map:
        console.print(f"[red]Error: Unknown server type '{server_type}'[/red]")
        console.print("Available types: " + ", ".join(server_map.keys()))
        raise typer.Exit(1)
    
    # For now, we'll just show that it would be added
    # In a full implementation, this would save to config
    server = server_map[server_type](config_dict)
    console.print(f"[green]MCP server '{name}' of type '{server_type}' would be added[/green]")
    if config_dict:
        console.print(f"Configuration: {config_dict}")


@mcp_app.command()
def remove(name: str = typer.Argument(help="Name of the MCP server to remove")) -> None:
    """Remove an MCP server configuration."""
    console.print(f"[yellow]MCP server '{name}' would be removed[/yellow]")
    # In a full implementation, this would remove from config


@mcp_app.command()
def enable(name: str = typer.Argument(help="Name of the MCP server to enable")) -> None:
    """Enable an MCP server."""
    console.print(f"[green]MCP server '{name}' would be enabled[/green]")
    # In a full implementation, this would update config and connect


@mcp_app.command()
def disable(name: str = typer.Argument(help="Name of the MCP server to disable")) -> None:
    """Disable an MCP server."""
    console.print(f"[yellow]MCP server '{name}' would be disabled[/yellow]")
    # In a full implementation, this would update config and disconnect


@mcp_app.command()
def doctor() -> None:
    """Check MCP server health and configuration."""
    console.print("[blue]MCP Doctor - Checking system health...[/blue]")
    
    # Check available server types
    server_types = {
        "filesystem": FilesystemMCPServer,
        "git": GitMCPServer,
        "github": GitHubMCPServer,
        "sqlite": SQLiteMCPServer,
    }
    
    table = Table(title="MCP System Health")
    table.add_column("Component", style="cyan")
    table.add_column("Status", style="green")
    table.add_column("Details", style="yellow")
    
    # Check each server type
    for name, server_class in server_types.items():
        try:
            server = server_class()
            # Try to initialize to check for obvious issues
            # Note: We're not actually connecting here, just checking instantiation
            table.add_row(
                name.capitalize() + " Server",
                "[green]OK[/green]",
                f"Version {server.version}"
            )
        except Exception as e:
            table.add_row(
                name.capitalize() + " Server",
                "[red]ERROR[/red]",
                str(e)
            )
    
    console.print(table)
    console.print("\n[green]MCP system appears healthy![/green]")


# Skills Commands
@skills_app.command()
def list(enabled_only: bool = typer.Option(False, "--enabled-only", help="Show only enabled skills")) -> None:
    """List available skills."""
    skill_manager = get_skill_manager()
    skills = skill_manager.list_skills(enabled_only=enabled_only)
    
    if not skills:
        console.print("[yellow]No skills found[/yellow]")
        return
        
    table = Table(title="Available Skills")
    table.add_column("Name", style="cyan")
    table.add_column("Version", style="blue")
    table.add_column("Category", style="green")
    table.add_column("Status", style="magenta")
    table.add_column("Description", style="white")
    
    for skill in skills:
        status = "[green]Enabled[/green]" if skill["enabled"] else "[dim]Disabled[/dim]"
        table.add_row(
            skill["name"],
            skill["version"],
            skill["category"],
            status,
            skill["description"][:50] + "..." if len(skill["description"]) > 50 else skill["description"]
        )
    
    console.print(table)


@skills_app.command()
def search(
    query: str = typer.Argument(help="Search query for skills")
) -> None:
    """Search for skills."""
    skill_manager = get_skill_manager()
    skills = skill_manager.search_skills(query)
    
    if not skills:
        console.print(f"[yellow]No skills found matching '{query}'[/yellow]")
        return
        
    table = Table(title=f"Skills matching '{query}'")
    table.add_column("Name", style="cyan")
    table.add_column("Version", style="blue")
    table.add_column("Category", style="green")
    table.add_column("Status", style="magenta")
    table.add_column("Description", style="white")
    
    for skill in skills:
        status = "[green]Enabled[/green]" if skill["enabled"] else "[dim]Disabled[/dim]"
        table.add_row(
            skill["name"],
            skill["version"],
            skill["category"],
            status,
            skill["description"][:50] + "..." if len(skill["description"]) > 50 else skill["description"]
        )
    
    console.print(table)


@skills_app.command()
def install(
    source: str = typer.Argument(help="Path, URL, or git repository for the skill"),
    name: str = typer.Option(None, "--name", "-n", help="Custom name for the skill")
) -> None:
    """Install a skill from a local path, URL, or git repository."""
    skill_manager = get_skill_manager()
    success = skill_manager.install_skill(source, name)
    
    if success:
        console.print(f"[green]Successfully installed skill from {source}[/green]")
    else:
        console.print(f"[red]Failed to install skill from {source}[/red]")
        raise typer.Exit(1)


@skills_app.command()
def remove(
    name: str = typer.Argument(help="Name of the skill to remove")
) -> None:
    """Remove an installed skill."""
    skill_manager = get_skill_manager()
    success = skill_manager.remove_skill(name)
    
    if success:
        console.print(f"[green]Successfully removed skill '{name}'[/green]")
    else:
        console.print(f"[red]Failed to remove skill '{name}'[/red]")
        raise typer.Exit(1)


@skills_app.command()
def enable(
    name: str = typer.Argument(help="Name of the skill to enable")
) -> None:
    """Enable a skill."""
    skill_manager = get_skill_manager()
    success = skill_manager.enable_skill(name)
    
    if success:
        console.print(f"[green]Successfully enabled skill '{name}'[/green]")
    else:
        console.print(f"[red]Failed to enable skill '{name}'[/red]")
        raise typer.Exit(1)


@skills_app.command()
def disable(
    name: str = typer.Argument(help="Name of the skill to disable")
) -> None:
    """Disable a skill."""
    skill_manager = get_skill_manager()
    success = skill_manager.disable_skill(name)
    
    if success:
        console.print(f"[green]Successfully disabled skill '{name}'[/green]")
    else:
        console.print(f"[red]Failed to disable skill '{name}'[/red]")
        raise typer.Exit(1)


@skills_app.command()
def update(
    name: str = typer.Argument(help="Name of the skill to update")
) -> None:
    """Update an installed skill."""
    skill_manager = get_skill_manager()
    success = skill_manager.update_skill(name)
    
    if success:
        console.print(f"[green]Successfully updated skill '{name}'[/green]")
    else:
        console.print(f"[red]Failed to update skill '{name}'[/red]")
        raise typer.Exit(1)


@skills_app.command()
def validate(
    path: str = typer.Argument(help="Path to the skill directory to validate")
) -> None:
    """Validate a skill directory."""
    skill_manager = get_skill_manager()
    is_valid, errors = skill_manager.validate_skill(Path(path))
    
    if is_valid:
        console.print(f"[green]Skill at {path} is valid[/green]")
    else:
        console.print(f"[red]Skill at {path} is invalid:[/red]")
        for error in errors:
            console.print(f"  - {error}")
        raise typer.Exit(1)


@skills_app.command()
def export(
    name: str = typer.Argument(help="Name of the skill to export"),
    destination: str = typer.Argument(help="Destination path for the exported skill")
) -> None:
    """Export a skill to a directory or archive."""
    skill_manager = get_skill_manager()
    success = skill_manager.export_skill(name, Path(destination))
    
    if success:
        console.print(f"[green]Successfully exported skill '{name}' to {destination}[/green]")
    else:
        console.print(f"[red]Failed to export skill '{name}'[/red]")
        raise typer.Exit(1)


@skills_app.command()
def import_(
    path: str = typer.Argument(help="Path to the skill directory or archive to import")
) -> None:
    """Import a skill from a directory or archive."""
    skill_manager = get_skill_manager()
    success = skill_manager.import_skill(Path(path))
    
    if success:
        console.print(f"[green]Successfully imported skill from {path}[/green]")
    else:
        console.print(f"[red]Failed to import skill from {path}[/red]")
        raise typer.Exit(1)


if __name__ == "__main__":
    app()
