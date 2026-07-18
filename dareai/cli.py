from __future__ import annotations

import typer
from rich.console import Console

from dareai.code_agent.context import CodeAgentContext
from dareai.code_agent.diff import DiffSystem
from dareai.code_agent.operations import RepositoryFileOps
from dareai.code_agent.refactor import RefactoringEngine
from dareai.code_agent.repository import RepositoryIndexer
from dareai.code_agent.search import RepositorySearchEngine
from dareai.config import AppConfig
from dareai.engine import AIEngine
from dareai.logging import LOGGER
from dareai.providers.router import route_task
from dareai.terminal.manager import TerminalAgent

app = typer.Typer(help="DareCode AI command-line interface")
console = Console()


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


if __name__ == "__main__":
    app()
