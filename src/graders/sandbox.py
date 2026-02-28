"""Sandboxed code execution via subprocess with resource limits."""

from __future__ import annotations

import subprocess
import sys
from dataclasses import dataclass


@dataclass
class SandboxResult:
    """Result of sandboxed code execution."""
    stdout: str
    stderr: str
    return_code: int
    timed_out: bool = False


class CodeSandbox:
    """Execute untrusted Python code in a restricted subprocess."""

    def __init__(
        self,
        timeout_seconds: int = 30,
        memory_limit_mb: int = 256,
    ) -> None:
        self.timeout_seconds = timeout_seconds
        self.memory_limit_mb = memory_limit_mb

    def execute(self, code: str) -> SandboxResult:
        """Run code in a sandboxed subprocess with resource limits."""
        memory_bytes = self.memory_limit_mb * 1024 * 1024

        # Build shell command with ulimit restrictions
        shell_cmd = (
            f"ulimit -v {memory_bytes // 1024} 2>/dev/null; "
            f"ulimit -u 64 2>/dev/null; "
            f"{sys.executable} -c {_shell_quote(code)}"
        )

        # Strip environment to prevent leaking API keys
        safe_env = {"PATH": "/usr/bin:/bin", "HOME": "/tmp", "LANG": "C.UTF-8"}

        try:
            proc = subprocess.run(
                ["bash", "-c", shell_cmd],
                capture_output=True,
                text=True,
                timeout=self.timeout_seconds,
                env=safe_env,
            )
            return SandboxResult(
                stdout=proc.stdout.strip(),
                stderr=proc.stderr.strip(),
                return_code=proc.returncode,
            )
        except subprocess.TimeoutExpired:
            return SandboxResult(
                stdout="",
                stderr=f"Execution timed out after {self.timeout_seconds}s",
                return_code=-1,
                timed_out=True,
            )


def _shell_quote(s: str) -> str:
    """Quote a string for safe use in shell commands."""
    return "'" + s.replace("'", "'\"'\"'") + "'"
