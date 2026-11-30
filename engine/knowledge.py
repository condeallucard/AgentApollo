"""KNOWLEDGE STATE: o que cada entidade sabe.

O conhecimento efetivo de um personagem = arquivo próprio ∪ conhecimento
comum das regiões da cadeia de localização dele ∪ conhecimento interno das
facções de que é membro.
"""

from __future__ import annotations

from .campaign import Campaign

SOURCES = ("witnessed", "told", "rumor", "canon", "deduced", "document", "magic")
CONFIDENCE = ("high", "medium", "low")


def holder_path(holder: str) -> str:
    return f"knowledge/{holder}.json"


def holder_kind(holder: str) -> str:
    if holder.startswith("_region_"):
        return "region"
    if holder.startswith("_faction_"):
        return "faction"
    if holder.startswith("_group_"):
        return "group"
    if holder == "_public":  # o portador público com faixa de alcance (opt_in, rules/social.json#public_reach)
        return "public"
    return "entity"


def group_ok(c: Campaign, group) -> bool:
    """Grupo de extras sem ficha (decisão do autor, 2026-10-20): quem, quantos, onde."""
    return isinstance(group, dict) and bool(group.get("who")) and isinstance(group.get("size"), int) and group["size"] >= 1 \
        and (not group.get("where") or c.location(group["where"]) is not None)


def holder_valid(c: Campaign, holder: str) -> bool:
    kind = holder_kind(holder)
    if kind == "region":
        return c.location(holder[len("_region_") :]) is not None
    if kind == "faction":
        return c.faction(holder[len("_faction_") :]) is not None
    if kind == "group":
        return group_ok(c, c.load(holder_path(holder), {}).get("group"))
    if kind == "public":
        return bool(c.universe.rules("social").get("public_reach"))
    return c.character(holder) is not None


def own_items(c: Campaign, holder: str) -> list[dict]:
    """Itens vigentes; o retirado por /retcon fica no arquivo, mas ninguém sabe dele."""
    return [i for i in c.load(holder_path(holder), {"items": []}).get("items", []) if not i.get("retracted")]


def sources_for(c: Campaign, character_id: str) -> list[str]:
    """Holders cujo conhecimento o personagem compartilha (incluindo ele)."""
    holders = [character_id]
    ch = c.character(character_id)
    if ch is None:
        return holders
    for loc in c.location_chain(ch.get("location")):
        holders.append(f"_region_{loc}")
    for fid in ch.get("faction_ids", []) or []:
        holders.append(f"_faction_{fid}")
    for fid, fac in c.factions().items():
        if character_id in (fac.get("members") or []) and f"_faction_{fid}" not in holders:
            holders.append(f"_faction_{fid}")
    return holders


def knowledge_of(c: Campaign, character_id: str) -> list[dict]:
    from .opt_in import PUBLIC, public_items

    out = []
    for holder in sources_for(c, character_id):
        for item in own_items(c, holder):
            rec = dict(item)
            rec["_holder"] = holder
            out.append(rec)
    for item in public_items(c, character_id):  # o público só até onde a faixa chega, ou a quem tem vínculo com quem postou
        out.append({**item, "_holder": PUBLIC})
    return out


def knowledge_ids(c: Campaign, character_id: str) -> set[str]:
    return {i["id"] for i in knowledge_of(c, character_id) if "id" in i}


def who_knows(c: Campaign, ref: str) -> list[dict]:
    """Quem tem item ligado a ``ref`` — fato, evento, entidade em ``about`` ou id (o 'mapa do segredo')."""
    found = []
    for rel in c.listdir("knowledge"):
        data = c.load(rel)
        for item in data.get("items", []):
            if item.get("retracted"):
                continue
            if ref in (item.get("fact"), item.get("event"), item.get("id")) or ref in (item.get("about") or []):
                found.append({"holder": data.get("holder"), "item": item})
    return found
