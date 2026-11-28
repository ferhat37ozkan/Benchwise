"""The per-user data folder, %LOCALAPPDATA%\\Benchwise.

Settings, saved scans (``scans``, ``partial``), the record of write-protected disks
(``locked_disks.json``) and downloaded updates all live here.  Before the rename, File Recovery
kept its part in %LOCALAPPDATA%\\RecoveryTool; the first call moves that over, so saved scans
and pending disk locks survive the update.  BENCHWISE_DATA points everything elsewhere (tests).
"""

from __future__ import annotations

import os
import shutil
import threading

_lock = threading.Lock()
_migrated = False


def _local():
    return os.environ.get("LOCALAPPDATA") or os.path.expanduser("~")


def folder():
    """The data folder, created if needed and with the old RecoveryTool data moved in."""
    override = os.environ.get("BENCHWISE_DATA")
    if override:
        os.makedirs(override, exist_ok=True)
        return override
    path = os.path.join(_local(), "Benchwise")
    os.makedirs(path, exist_ok=True)
    _migrate(os.path.join(_local(), "RecoveryTool"), path)
    return path


def _migrate(old, new):
    """Move every entry of the old folder that the new one does not have yet; drop the old folder
    once it is empty.  Never overwrites, never raises: a file in use is simply tried next time."""
    global _migrated
    with _lock:
        if _migrated:
            return
        _migrated = True
        if not os.path.isdir(old):
            return
        for name in os.listdir(old):
            src, dst = os.path.join(old, name), os.path.join(new, name)
            try:
                if not os.path.exists(dst):
                    shutil.move(src, dst)
                elif os.path.isdir(src) and os.path.isdir(dst):
                    for sub in os.listdir(src):                     # scans\, partial\: merge
                        if not os.path.exists(os.path.join(dst, sub)):
                            shutil.move(os.path.join(src, sub), os.path.join(dst, sub))
                    os.rmdir(src)
            except OSError:
                pass
        try:
            os.rmdir(old)
        except OSError:
            pass
