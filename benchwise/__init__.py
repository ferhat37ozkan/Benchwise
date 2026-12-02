"""Benchwise - an open-source workbench of disk, hardware and Windows tools.

The window (``benchwise.shell``) shows categories as big cards; each category holds tool cards.
The tools live in their own packages: File Recovery is ``benchwise.recovery``.

Only constants here, so that every package can import the identity without pulling in the UI.
"""

import os as _os

__version__ = "1.9.0"
NAME = "Benchwise"
DOMAIN = "idlepose.com"
APP_NAME = NAME                           # window title, message boxes, reports, command-line help
CONTACT = "%s@%s" % (NAME, DOMAIN)        # contact address in the footer
REPO = "ferhat37ozkan/Benchwise"          # GitHub repository whose releases the update check reads

# The development switches were called RECOVERYTOOL_* before the rename; keep the old names working.
for _k, _v in list(_os.environ.items()):
    if _k.upper().startswith("RECOVERYTOOL_"):
        _os.environ.setdefault("BENCHWISE_" + _k[len("RECOVERYTOOL_"):].upper(), _v)
del _os
