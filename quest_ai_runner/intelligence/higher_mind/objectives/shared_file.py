"""Writing a file that a person may be editing at the same time."""
from __future__ import annotations

import os
import tempfile
from pathlib import Path


def write_whole(path: Path, content: str) -> None:      # standards-waive: logic-in-its-layer it judges nothing and the hub offers no file writing of its own
    """Put ``content`` in place in one step: whoever reads or saves the file meanwhile finds the old text or the new one, never half of it. The file keeps its permissions."""
    path.parent.mkdir(parents=True, exist_ok=True)
    target = path.resolve()      # a link stays a link
    handle, beside = tempfile.mkstemp(prefix=f".{target.name}.", dir=str(target.parent))
    try:
        with os.fdopen(handle, "w", encoding="utf-8") as out:
            out.write(content)
        if target.exists():
            held = target.stat()
            os.chmod(beside, held.st_mode & 0o7777)
            if held.st_gid != os.stat(beside).st_gid:
                os.chown(beside, -1, held.st_gid)
        else:
            os.chmod(beside, 0o664)
        os.replace(beside, target)
    except BaseException:
        Path(beside).unlink(missing_ok=True)
        raise
