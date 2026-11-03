import traceback
from pathlib import Path
from engine import turns
from engine.campaign import Campaign

def debug(c, rel, turn):
    c.stage(rel, turn)
    try:
        return [], turns.apply_turn(c, rel, dry_run=True).get('warnings', [])
    except Exception:
        traceback.print_exc()
        raise
    finally:
        c.discard()
turns._dry_run=debug
turns.add_pieces(Campaign.open('dante_silbern'), Path('campaigns/dante_silbern/gm/turno80_lote.txt').read_text(encoding='utf-8-sig').splitlines())
