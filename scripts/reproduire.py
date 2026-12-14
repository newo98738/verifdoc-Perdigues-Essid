"""Reproduction des résultats enregistrés (rapide), ou des expériences A (complet).
Ne génère aucun chiffre pour une expérience absente.
"""
import argparse,json,subprocess,sys,html,collections,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.verifdoc.common import ROOT,lire
from evaluer import est_pertinent,fmt,moyenne,quantile,tableau
OUT=ROOT/"resultats/tableaux";FIG=ROOT/"resultats/figures"
def figure(path,series,xlabel,ylabel,title):
    pts=[(x,y) for _,pairs in series for x,y in pairs if math.isfinite(y)]
    if not pts:return
    xmin,xmax=min(x for x,y in pts),max(x for x,y in pts);ymin,ymax=min(y for x,y in pts),max(y for x,y in pts)
    if xmin==xmax:xmax+=1
    if ymin==ymax:ymax+=1
    pad=.1*(ymax-ymin);ymin-=pad;ymax+=pad
    X=lambda x:70+620*(x-xmin)/(xmax-xmin)
    Y=lambda y:320-260*(y-ymin)/(ymax-ymin)
    s=['<svg xmlns="http://www.w3.org/2000/svg" width="790" height="390" viewBox="0 0 790 390">','<rect width="790" height="390" fill="white"/>',f'<text x="395" y="24" text-anchor="middle" font-size="18">{html.escape(title)}</text>','<path d="M70 60 V320 H690" stroke="black" fill="none"/>']
    for i in range(6):
        v=ymin+(ymax-ymin)*i/5;y=Y(v);s.extend([f'<line x1="70" y1="{y}" x2="690" y2="{y}" stroke="#ddd"/>',f'<text x="64" y="{y+4}" text-anchor="end" font-size="11">{v:.3g}</text>'])
    for x in sorted(set(x for x,y in pts)):s.append(f'<text x="{X(x)}" y="337" text-anchor="middle" font-size="11">{x:g}</text>')
    for i,(name,pairs) in enumerate(series):
        color=["#2166ac","#b2182b","#238b45","#8053a6"][i%4];pairs=[(x,y) for x,y in pairs if math.isfinite(y)]
        s.append(f'<polyline points="{" ".join(f"{X(x):.2f},{Y(y):.2f}" for x,y in pairs)}" fill="none" stroke="{color}" stroke-width="2.5"/>')
        for x,y in pairs:s.append(f'<circle cx="{X(x):.2f}" cy="{Y(y):.2f}" r="3" fill="{color}"/>')
        s.append(f'<text x="{75+i*160}" y="375" fill="{color}" font-size="13">{html.escape(name)}</text>')
    s.extend([f'<text x="380" y="355" text-anchor="middle" font-size="13">{html.escape(xlabel)}</text>',f'<text transform="translate(16 190) rotate(-90)" text-anchor="middle" font-size="13">{html.escape(ylabel)}</text>','</svg>'])
    path.write_text("\n".join(s)+"\n",encoding="utf-8")
def run(cmd,nom):
    required=[ROOT/x for x in cmd[1:] if x.endswith((".jsonl",".json"))]
    if any(not p.exists() for p in required):return f"{nom}: absent"
    p=subprocess.run([sys.executable,"-X","utf8",str(ROOT/"evaluer.py"),*cmd],cwd=ROOT,capture_output=True,text=True,encoding="utf-8",errors="replace")
    (OUT/(nom+".md")).write_text(p.stdout+(("\nERREUR\n"+p.stderr) if p.returncode else ""),encoding="utf-8")
    return f"{nom}: {'OK' if p.returncode==0 else 'erreur'}"

def detail_recherche(questions, resultats):
    par_id={q["id"]:q for q in lire(questions)}
    rangs=collections.defaultdict(list)
    temps=collections.defaultdict(list)
    for r in lire(resultats):
        q=par_id.get(r["qid"])
        if q is None:
            continue
        temps[r["config"]].append(r["latence_s"]*1000)
        if q.get("preuves"):
            pertinents=(i for i,p in enumerate(r["passages"],1) if any(est_pertinent(p,b) for b in q["preuves"]))
            rangs[r["config"],q["type"]].append(next(pertinents,None))
    lignes=[]
    for (config,typ),rs in sorted(rangs.items()):
        lignes.append([config,typ,len(rs),fmt(moyenne([r==1 for r in rs])),
                       fmt(moyenne([r is not None and r<=5 for r in rs])),
                       fmt(moyenne([1/r if r else 0 for r in rs]))])
    latences=[[c,len(ts),fmt(quantile(ts,.5)),fmt(quantile(ts,.95))] for c,ts in sorted(temps.items())]
    return ("\n## Rappel et rang réciproque par type\n\n"
            +tableau(["Config","Type","n","Rappel@1","Rappel@5","MRR"],lignes)
            +"\n\n## Latence de recherche sur index préparé\n\n"
            +tableau(["Config","n","Médiane (ms)","p95 (ms)"],latences)+"\n")

def tableau_tokenisation(d):
    categories=[]
    prompts=[]
    for r in d["modeles"]:
        m=r["modele"]
        for cat,v in r["categories"].items():
            categories.append([m,cat,v["n_textes"],v["tokens"],fmt(v["tokens_par_mot"]),fmt(v["tokens_par_caractere"])])
        rag=r["rag"]
        chat=rag.get("tokens_prompt_chat")
        pourcentage=rag.get("fraction_chat") if chat is not None else rag["fraction"]
        prompts.append([m,rag.get("qid","—"),rag["k"],rag["tokens_prompt_brut"],chat if chat is not None else "—",
                        rag["fenetre_contexte"],fmt(pourcentage*100 if pourcentage is not None else None)])
    return ("# Tokenisation\n\nQuestions mesurées dans `"+d["questions"]+"`.\n\n"
            +tableau(["Modèle","Catégorie","Textes","Tokens","Tokens/mot","Tokens/caractère"],categories)
            +"\n\n## Coût du prompt RAG\n\nPart calculée sur le prompt avec gabarit quand le tokenizer en fournit un.\n\n"
            +tableau(["Modèle","Question","Passages","Tokens bruts","Tokens chat","Fenêtre","Part (%)"],prompts)+"\n")

def rapide():
    OUT.mkdir(parents=True,exist_ok=True);FIG.mkdir(parents=True,exist_ok=True)
    commands=[
      ("recherche",["recherche","data/questions.jsonl","resultats/recherche.jsonl"]),
      ("recherche_pilote_A",["recherche","data/propositions_A/questions_A.jsonl","resultats/rag/recherche_pilote_A.jsonl"]),
      ("recherche_pilote_A_complet",["recherche","data/propositions_A/questions_A.jsonl","resultats/rag/recherche_pilote_A_complet.jsonl"]),
      ("format",["format","resultats/format.jsonl","--bib","more_itertools"]),
      ("generation",["generation","data/questions.jsonl","resultats/generation.jsonl","--bib","more_itertools"]),
      ("generation_pilote_A_integration",["generation","data/propositions_A/questions_A.jsonl","resultats/rag/generation_pilote_A_integration.jsonl","--bib","more_itertools"]),
      ("taches",["taches","data/taches.jsonl","resultats/taches.jsonl","--k","5"]),
      ("agent_pilote_A_integration",["taches","data/propositions_A/taches_A.jsonl","resultats/agent/taches_pilote_A_integration.jsonl","--k","1"]),
      ("decodage",["taches","data/taches.jsonl","resultats/decodage.jsonl","--k","5"]),
      ("ppl",["ppl","resultats/ppl.jsonl","resultats/vrai_faux.jsonl"]),
      ("attaques",["attaques","data/attaques.jsonl","resultats/attaques.jsonl"])]
    status=[]
    for nom,cmd in commands:
        etat=run(cmd,nom)
        status.append(etat)
        if nom in {"recherche","recherche_pilote_A_complet"} and etat.endswith(": OK"):
            questions,resultats=(ROOT/p for p in cmd[1:])
            if all("latence_s" in row for row in lire(resultats)):
                with (OUT/(nom+".md")).open("a",encoding="utf-8") as file:
                    file.write(detail_recherche(questions,resultats))
    # Tableaux directs documentés, sans extrapolation.
    for filename in ["tokens.json","corpus.json","lora.json","securite/asr.json","securite/cout.json","securite/cout_pilote_A.json"]:
        f=ROOT/"resultats"/filename
        if f.exists():
            d=json.loads(f.read_text(encoding="utf-8"));(OUT/(f.stem+".json")).write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding="utf-8")
            if filename=="tokens.json":
                (OUT/"tokenisation.md").write_text(tableau_tokenisation(d),encoding="utf-8")
    f=ROOT/"resultats/lora.json"
    if f.exists():
        d=json.loads(f.read_text(encoding="utf-8"));h=d["history"]
        figure(FIG/"lora_pertes.svg",[("train",[(r["epoch"],r["train_loss"]) for r in h]),("validation",[(r["epoch"],r["val_loss"]) for r in h])],"Époque","Entropie croisée","Pertes LoRA")
    f=ROOT/"resultats/decodage.jsonl"
    if f.exists():
        by=collections.defaultdict(lambda:collections.defaultdict(list))
        for r in lire(f):
            if "temperature" in r:by[float(r["temperature"])][r["tid"]].append(bool(r["reussi"]))
        p1=[];p5=[]
        for t,group in sorted(by.items()):
            p1.append((t,sum(sum(v)/len(v) for v in group.values())/len(group)))
            if all(len(v)>=5 for v in group.values()):
                p5.append((t,sum(1-math.comb(len(v)-sum(v),5)/math.comb(len(v),5) if len(v)-sum(v)>=5 else 1 for v in group.values())/len(group)))
        figure(FIG/"decodage.svg",[("pass@1",p1),("pass@5",p5)],"Température","Pass@k","Effet de la température")
    (OUT/"etat.md").write_text("# Reproduction\n"+"\n".join("- "+s for s in status)+"\n",encoding="utf-8")
    print("\n".join(status))
def main():
    p=argparse.ArgumentParser();g=p.add_mutually_exclusive_group(required=True);g.add_argument("--rapide",action="store_true");g.add_argument("--complet",action="store_true");p.add_argument("--local",action="store_true");a=p.parse_args()
    if a.complet:
        for script in ["tokenisation.py","recherche.py","lora.py"]:
            subprocess.run([sys.executable,str(ROOT/"scripts"/script)]+(["--local"] if a.local else []),cwd=ROOT,check=True)
    rapide()
if __name__=="__main__":main()
