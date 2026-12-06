"""Uploader wrapper invoking ``zilog-smartcable`` for PlatformIO."""

import os
import shutil
import subprocess
import sys
from typing import List, Optional


class SmartCableUploader:
    """Builds and executes ``zilog-smartcable load`` commands for eZ80 targets."""

    def __init__(self, base_cmd: Optional[List[str]] = None) -> None:
        self.base_cmd = base_cmd if base_cmd is not None else self.resolve_command()

    @staticmethod
    def resolve_command() -> List[str]:
        """Locate the ``zilog-smartcable`` CLI or its pyenv Python module."""
        exe = shutil.which("zilog-smartcable")
        if exe:
            return [exe]
        pyenv_py = os.path.expanduser(
            "~/.pyenv/versions/zilog-smartcable/bin/python"
        )
        if os.path.isfile(pyenv_py):
            return [pyenv_py, "-m", "zilog_smartcable"]
        return [sys.executable, "-m", "zilog_smartcable"]

    def build_command(
        self,
        firmware: str,
        upload_port: str = "",
        reset: bool = False,
    ) -> List[str]:
        """Construct the ``zilog-smartcable load`` argument list."""
        cmd = list(self.base_cmd)
        if upload_port:
            cmd.extend(["--serial", upload_port])
        cmd.extend(["load", firmware, "--verify", "--run"])
        if not reset:
            cmd.append("--no-reset")
        return cmd

    def upload(
        self,
        firmware: str,
        upload_port: str = "",
        reset: bool = False,
    ) -> int:
        """Execute the upload command and return the process exit code."""
        cmd = self.build_command(firmware, upload_port=upload_port, reset=reset)
        print("Executing:", " ".join(cmd))
        try:
            return subprocess.call(cmd)
        except FileNotFoundError:
            print(
                "Error: zilog-smartcable not found. Install it or activate its pyenv.",
                file=sys.stderr,
            )
            return 1


def main() -> int:
    """CLI entrypoint called by PlatformIO's SCons ``upload`` target."""
    if len(sys.argv) < 2:
        print("Usage: upload.py <firmware.hex> [upload_port] [reset]", file=sys.stderr)
        return 2

    firmware = sys.argv[1]
    upload_port = sys.argv[2] if len(sys.argv) > 2 else ""
    reset_flag = (sys.argv[3] if len(sys.argv) > 3 else "false").lower() == "true"

    uploader = SmartCableUploader()
    return uploader.upload(firmware, upload_port=upload_port, reset=reset_flag)


if __name__ == "__main__":
    sys.exit(main())
