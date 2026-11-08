from __future__ import annotations

import json
import os
import tempfile
import time
from pathlib import Path
from typing import Any

from .errors import EngineError


def load_json(path: Path) -> Any:
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except FileNotFoundError:
        raise EngineError("FILE_NOT_FOUND", f"arquivo não encontrado: {path}") from None
    except json.JSONDecodeError as exc:
        raise EngineError("BAD_JSON", f"JSON inválido em {path}: {exc}") from None


def dump_json(data: Any) -> str:
    return json.dumps(data, ensure_ascii=False, indent=2) + "\n"


def write_atomic(path: Path, text: str) -> None:
    """Grava por arquivo temporário + rename, para nunca deixar meio arquivo."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=".tmp-", suffix=path.suffix, dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
        for wait in (0.1, 0.3, 1.0, None):  # o sincronizador (OneDrive) ou o antivírus seguram o destino por instantes
            try:
                os.replace(tmp, path)
                break
            except PermissionError:
                if wait is None:
                    raise
                time.sleep(wait)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise
