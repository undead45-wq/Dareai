from __future__ import annotations

import os
import tempfile
from pathlib import Path

import pytest

from dareai.terminal.manager import CommandExecutionError, ProcessManager, TerminalAgent


def test_terminal_agent_can_run_simple_command(tmp_path: Path) -> None:
    agent = TerminalAgent(workdir=tmp_path)
    result = agent.run("python -c \"print('ok')\"", timeout=10)

    assert result.exit_code == 0
    assert "ok" in result.stdout


def test_terminal_agent_rejects_dangerous_command(tmp_path: Path) -> None:
    agent = TerminalAgent(workdir=tmp_path)

    with pytest.raises(CommandExecutionError):
        agent.run("rm -rf /tmp/does-not-matter", confirm=False)


def test_process_manager_tracks_jobs(tmp_path: Path) -> None:
    manager = ProcessManager(workdir=tmp_path)
    job = manager.start("python -c \"import time; time.sleep(0.2)\"", background=True)

    assert job.job_id
    assert manager.get_job(job.job_id)

    manager.stop(job.job_id)


def test_terminal_agent_supports_environment_override(tmp_path: Path) -> None:
    agent = TerminalAgent(workdir=tmp_path, env={"CUSTOM_VAR": "hello"})
    result = agent.run("python -c \"import os; print(os.getenv('CUSTOM_VAR'))\"", timeout=10)

    assert result.stdout.strip() == "hello"
