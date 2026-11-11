import re,glob,os,collections
H=os.path.expanduser("~")
AP=re.compile(r"engine[\\\"', ]+apply[\\\"', ]+(dante_silbern|don_asura|klein_caelwyn)")
STATE=r"campaigns[\/]+(?:dante_silbern|don_asura|klein_caelwyn)[\/]+(?:entities|world|threads|relationships|quests|knowledge|agent_state|turns)"
W=re.compile(r"(json\.dump\(|write_text\(|open\([^)]{0,200}['\\\"]w['\\\"]|Set-Content|Out-File|\*\*\* (?:Update|Add) File:[^\n]{0,80}"+STATE+r"|\"(?:Write|Edit|StrReplace|search_replace|edit_file|write)\"[^\n]{0,300}"+STATE+")")
src={"Claude (app)":glob.glob(H+"/.claude/projects/C--Users-Daniel-OneDrive-Documentos-MUSHOKU-TENSEI-RPG/*.jsonl"),
     "Codex":glob.glob(H+"/.codex/sessions/**/*.jsonl",recursive=True),
     "Grok (Cursor)":glob.glob(H+"/.cursor/projects/c-Users-Daniel-OneDrive-Documentos-MUSHOKU-TENSEI-RPG/agent-transcripts/**/*.jsonl",recursive=True)}
for m,fs in src.items():
    game=hit=0; n=0
    for f in fs:
        lines=open(f,encoding="utf-8",errors="ignore").read().splitlines()
        if not any(AP.search(l) for l in lines): continue
        if any(re.search(r"/engine/\w+\.py|engine\\\w+\.py",l) and re.search(r"Edit|apply_patch|Update File",l) for l in lines): continue  # sessão de Dev
        game+=1
        k=sum(1 for l in lines if W.search(l) and re.search(STATE,l))
        n+=k; hit+= k>0
    print(f"{m:14} sessões de jogo {game:3}  com escrita de estado por fora {hit:3}  escritas {n}")
