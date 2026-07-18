from __future__ import annotations

import os
import shlex
import subprocess
import sys
import threading
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional


class CommandExecutionError(RuntimeError):
    """Raised when a terminal command cannot be executed safely."""


@dataclass(slots=True)
class CommandResult:
    """Represents the output and exit state of a command execution."""

    command: str
    exit_code: int
    stdout: str = ""
    stderr: str = ""
    duration: float = 0.0
    cwd: str = ""


@dataclass(slots=True)
class Job:
    """Represents a running or completed background job."""

    job_id: str
    command: str
    process: Optional[subprocess.Popen[str]] = None
    started_at: float = field(default_factory=time.time)
    stdout: List[str] = field(default_factory=list)
    stderr: List[str] = field(default_factory=list)
    exit_code: Optional[int] = None


class TerminalAgent:
    """Safely execute commands with permission controls and output capture."""

    DANGEROUS_COMMANDS = {
        "rm",
        "mv",
        "chmod",
        "chown",
        "sudo",
        "reboot",
        "shutdown",
        "mkfs",
        "dd",
        "format",
    }

    RISKY_PREFIXES = ("git reset --hard", "git clean -fd")

    def __init__(self, workdir: Optional[Path | str] = None, env: Optional[Dict[str, str]] = None) -> None:
        self.workdir = Path(workdir or os.getcwd()).resolve()
        self.env = dict(os.environ)
        if env:
            self.env.update(env)
        self._history: List[CommandResult] = []
        self._jobs: Dict[str, Job] = {}
        self._approval_mode = "always ask"

    def run(self, command: str, *, timeout: Optional[float] = None, confirm: bool = False, stream: bool = False) -> CommandResult:
        if not command.strip():
            raise CommandExecutionError("Command cannot be empty")
        if self._requires_confirmation(command) and not confirm:
            raise CommandExecutionError("Command requires explicit confirmation")

        sanitized = self._sanitize_command(command)
        start = time.time()
        process = subprocess.Popen(
            sanitized,
            cwd=str(self.workdir),
            env=self.env,
            shell=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        stdout, stderr = process.communicate(timeout=timeout)
        duration = time.time() - start
        result = CommandResult(command=sanitized, exit_code=process.returncode or 0, stdout=stdout, stderr=stderr, duration=duration, cwd=str(self.workdir))
        self._history.append(result)
        return result

    def start(self, command: str, *, background: bool = False, confirm: bool = False) -> Job:
        if self._requires_confirmation(command) and not confirm:
            raise CommandExecutionError("Command requires explicit confirmation")
        sanitized = self._sanitize_command(command)
        process = subprocess.Popen(
            sanitized,
            cwd=str(self.workdir),
            env=self.env,
            shell=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=1,
        )
        job_id = f"job-{len(self._jobs) + 1}"
        job = Job(job_id=job_id, command=sanitized, process=process)
        self._jobs[job_id] = job
        if background:
            thread = threading.Thread(target=self._monitor_job, args=(job,), daemon=True)
            thread.start()
        return job

    def history(self) -> List[CommandResult]:
        return list(self._history)

    def pwd(self) -> str:
        return str(self.workdir)

    def cd(self, path: str) -> str:
        new_path = (self.workdir / path).resolve() if not Path(path).is_absolute() else Path(path).resolve()
        if not str(new_path).startswith(str(self.workdir.parent)) and not str(new_path).startswith(str(self.workdir)):
            raise CommandExecutionError("Working directory is outside the allowed scope")
        self.workdir = new_path
        return str(self.workdir)

    def get_job(self, job_id: str) -> Optional[Job]:
        return self._jobs.get(job_id)

    def list_jobs(self) -> List[Job]:
        return list(self._jobs.values())

    def stop(self, job_id: str) -> None:
        job = self._jobs.get(job_id)
        if job is None:
            raise CommandExecutionError(f"Unknown job: {job_id}")
        if job.process is not None:
            job.process.terminate()
            job.process.wait(timeout=5)
        job.exit_code = 1

    def restart(self, job_id: str) -> Job:
        self.stop(job_id)
        job = self._jobs[job_id]
        return self.start(job.command, background=True, confirm=True)

    def kill(self, job_id: str) -> None:
        job = self._jobs.get(job_id)
        if job is None:
            raise CommandExecutionError(f"Unknown job: {job_id}")
        if job.process is not None:
            job.process.kill()
            job.process.wait(timeout=5)
        job.exit_code = 137

    def _monitor_job(self, job: Job) -> None:
        if job.process is None:
            return
        stdout, stderr = job.process.communicate()
        job.stdout.extend(stdout.splitlines())
        job.stderr.extend(stderr.splitlines())
        job.exit_code = job.process.returncode

    def _sanitize_command(self, command: str) -> str:
        return shlex.join(shlex.split(command)) if command else command

    def _requires_confirmation(self, command: str) -> bool:
        lowered = command.strip().lower()
        if any(token in lowered for token in self.DANGEROUS_COMMANDS):
            return True
        return any(lowered.startswith(prefix) for prefix in self.RISKY_PREFIXES)


class ProcessManager(TerminalAgent):
    """Compatibility wrapper for process lifecycle management."""

    pass
