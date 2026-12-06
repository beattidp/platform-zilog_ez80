"""PlatformIO platform definition for the Zilog eZ80 family.

Provides ``Zilog_ez80Platform`` (matching ``PlatformFactory.get_clsname("zilog_ez80")``)
and registers the ``smartcable`` GDB RSP debug server backed by ``zilog-smartcable``.
"""

import os
import shutil
from typing import Any, Dict, List, Optional, Tuple

from platformio.public import PlatformBase


def _resolve_smartcable_cmd() -> Tuple[str, List[str]]:
    """Resolve the ``zilog-smartcable`` CLI executable and base arguments.

    Checks ``PATH`` first, then the dedicated ``zilog-smartcable`` pyenv
    virtualenv, and finally falls back to ``python3 -m zilog_smartcable``.
    """
    exe = shutil.which("zilog-smartcable")
    if exe:
        return exe, ["gdbserver"]

    pyenv_py = os.path.expanduser(
        "~/.pyenv/versions/zilog-smartcable/bin/python"
    )
    if os.path.isfile(pyenv_py):
        return pyenv_py, ["-m", "zilog_smartcable", "gdbserver"]

    return "python3", ["-m", "zilog_smartcable", "gdbserver"]


class Zilog_ez80Platform(PlatformBase):
    """PlatformIO platform class for Zilog eZ80 targets (e.g., eZ80L92, eZ80F91)."""

    def get_boards(self, id_: Optional[str] = None) -> Any:
        """Return board manifest(s) augmented with default Smart Cable debug config."""
        result = super().get_boards(id_)
        if not result:
            return result
        if id_:
            return self._add_default_debug_tools(result)
        for key, value in result.items():
            result[key] = self._add_default_debug_tools(value)
        return result

    def _add_default_debug_tools(self, board: Any) -> Any:
        """Attach the ``smartcable`` GDB RSP debug server configuration if absent."""
        debug: Dict[str, Any] = board.manifest.get("debug", {})
        if "tools" not in debug:
            debug["tools"] = {}

        if "smartcable" not in debug["tools"]:
            exe, args = _resolve_smartcable_cmd()
            debug["tools"]["smartcable"] = {
                "onboard": False,
                "default": True,
                "port": "localhost:3333",
                "server": {
                    "executable": exe,
                    "arguments": args + ["--host", "127.0.0.1", "--port", "3333"],
                },
            }

        board.manifest["debug"] = debug
        return board
