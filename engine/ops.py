"""Operações de estado declaradas no registro do turno.

Caminhos: ``stats.hp.current``, ``inventory.carried[id=item_x].qty``,
``edges[to=pc_rudi].bond``, ``items[0]``.
"""

from __future__ import annotations

import copy
import re
from typing import Any

from .errors import EngineError

OPS = ("set", "inc", "merge", "append", "remove", "create")
# o inc não cria caminho (o erro de digitação não vira campo); a primeira vez é o set no caminho inteiro (shaka T000055)
INC_FIRST = ("; a primeira vez é op set no mesmo caminho (o set cria o que falta, ex.: op set <id> training.<arte>.hours <h>), "
             "nunca o set no campo pai, que troca o que já estava nele")
_SEG = re.compile(r"^([A-Za-z0-9_\-]+)?((?:\[[^\]]+\])*)$")
_SEL = re.compile(r"\[([^\]]+)\]")


def parse_path(path: str) -> list[tuple[str, Any]]:
    """Lista de passos: ('key', nome) | ('index', n) | ('match', (campo, valor))."""
    if not isinstance(path, str) or not path:
        raise EngineError("BAD_PATH", "caminho de campo vazio")
    steps: list[tuple[str, Any]] = []
    for part in path.split("."):
        m = _SEG.match(part)
        if not m:
            raise EngineError("BAD_PATH", f"segmento inválido: {part!r}")
        if m.group(1):
            steps.append(("key", m.group(1)))
        for sel in _SEL.findall(m.group(2) or ""):
            if sel.isdigit():
                steps.append(("index", int(sel)))
            elif "=" in sel:
                field, value = sel.split("=", 1)
                steps.append(("match", (field.strip(), value.strip())))
            else:
                raise EngineError("BAD_PATH", f"seletor inválido: [{sel}]")
    return steps


def _step(node: Any, step: tuple[str, Any], create: bool, path: str) -> Any:
    kind, arg = step
    if kind == "key":
        if not isinstance(node, dict):
            raise EngineError("BAD_PATH", f"{path}: '{arg}' não é campo de objeto")
        if arg not in node:
            if not create:
                raise EngineError("PATH_NOT_FOUND", f"{path}: campo '{arg}' não existe")
            node[arg] = {}
        return node[arg]
    if kind == "index":
        if not isinstance(node, list) or arg >= len(node):
            raise EngineError("PATH_NOT_FOUND", f"{path}: índice {arg} inexistente")
        return node[arg]
    field, value = arg
    if not isinstance(node, list):
        raise EngineError("BAD_PATH", f"{path}: seletor em algo que não é lista")
    for item in node:
        if isinstance(item, dict) and str(item.get(field)) == value:
            return item
    raise EngineError("PATH_NOT_FOUND", f"{path}: nenhum item com {field}={value}")


def get(doc: Any, path: str) -> Any:
    node = doc
    for step in parse_path(path):
        node = _step(node, step, False, path)
    return node


def _parent_and_last(doc: Any, path: str, create: bool) -> tuple[Any, tuple[str, Any]]:
    steps = parse_path(path)
    node = doc
    for step in steps[:-1]:
        node = _step(node, step, create, path)
    return node, steps[-1]


def apply_op(doc: Any, op: dict) -> Any:
    """Aplica ``op`` sobre uma cópia de ``doc`` e devolve (novo_doc, antes, depois)."""
    kind = op.get("op")
    if kind not in OPS or kind == "create":
        raise EngineError("BAD_OP", f"operação inválida aqui: {kind}")
    path = op.get("path")
    new = copy.deepcopy(doc)
    try:
        parent, (lkind, larg) = _parent_and_last(new, path, create=(kind == "set"))
    except EngineError as exc:
        if kind == "inc" and exc.code == "PATH_NOT_FOUND":
            raise EngineError(exc.code, exc.message + INC_FIRST) from None
        raise
    if lkind == "match":
        target = _step(parent, (lkind, larg), False, path)
        before = copy.deepcopy(target)
        if kind == "merge":
            if not isinstance(op.get("value"), dict):
                raise EngineError("BAD_OP", "merge exige objeto")
            target.update(op["value"])
        elif kind == "set":
            idx = parent.index(target)
            parent[idx] = op.get("value")
        elif kind == "remove":  # caminho[id=x] já seleciona o item: é o mesmo que path + match
            parent.pop(next(i for i, x in enumerate(parent) if x is target))
            return new, before, None
        else:
            raise EngineError("BAD_OP", f"{kind} não se aplica a um item de lista selecionado; use um campo dele")
        return new, before, get(new, path) if kind != "set" else op.get("value")

    container_is_list = lkind == "index"
    key = larg
    if container_is_list:
        if not isinstance(parent, list) or key >= len(parent):
            raise EngineError("PATH_NOT_FOUND", f"{path}: índice inexistente")
        before = copy.deepcopy(parent[key])
    else:
        if not isinstance(parent, dict):
            raise EngineError("BAD_PATH", f"{path}: destino não é objeto")
        before = copy.deepcopy(parent.get(key))

    def current() -> Any:
        return parent[key] if container_is_list else parent.get(key)

    def assign(value: Any) -> None:
        parent[key] = value

    if kind == "set":
        assign(op.get("value"))
    elif kind == "inc":
        val = op.get("value")
        cur = current()
        if not isinstance(val, (int, float)) or isinstance(val, bool):
            raise EngineError("BAD_OP", "inc exige número")
        if cur is None:
            if not container_is_list and key not in parent:
                raise EngineError("PATH_NOT_FOUND", f"{path}: campo inexistente para inc{INC_FIRST}")
            cur = 0
        if not isinstance(cur, (int, float)) or isinstance(cur, bool):
            raise EngineError("BAD_OP", f"{path}: inc em campo não numérico")
        assign(cur + val)
    elif kind == "merge":
        cur = current()
        if not isinstance(cur, dict) or not isinstance(op.get("value"), dict):
            raise EngineError("BAD_OP", f"{path}: merge exige objeto nos dois lados")
        cur.update(op["value"])
    elif kind == "append":
        cur = current()
        if not isinstance(cur, list):
            raise EngineError("BAD_OP", f"{path}: append exige lista")
        cur.append(copy.deepcopy(op.get("value")))
    elif kind == "remove":
        cur = current()
        match = op.get("match")
        # campo de objeto sem match: tira a chave; lista sem match segue recusada
        if match is None and not container_is_list and not isinstance(cur, list):
            if key not in parent:
                raise EngineError("PATH_NOT_FOUND", f"{path}: campo inexistente")
            del parent[key]
            return new, before, None
        if not isinstance(cur, list) or not isinstance(match, dict):
            raise EngineError("BAD_OP", f"{path}: remove exige lista e 'match'")
        kept = [i for i in cur if not (isinstance(i, dict) and all(i.get(k) == v for k, v in match.items()))]
        if len(kept) == len(cur):
            raise EngineError("PATH_NOT_FOUND", f"{path}: nada casa com {match}")
        assign(kept)
    return new, before, current()
