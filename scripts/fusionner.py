"""Fusion explicite, refuse le dépassement du quota IA et les relectures manquantes."""
import argparse,sys,collections
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.verifdoc.common import ROOT,lire,ecrire
def main():
    p=argparse.ArgumentParser();p.add_argument("--questions-a",required=True);p.add_argument("--questions-b",required=True);p.add_argument("--taches-a",required=True);p.add_argument("--taches-b",required=True);a=p.parse_args()
    qs=lire(a.questions_a)+lire(a.questions_b);ts=lire(a.taches_a)+lire(a.taches_b)
    for typ,rows in [("questions",qs),("taches",ts)]:
        if len({r["id"] for r in rows})!=len(rows):raise ValueError("IDs dupliqués : "+typ)
        for r in rows:
            if r.get("auteur") not in {"A","B"} or r.get("verifie_par")!={"A":"B","B":"A"}[r["auteur"]]:raise ValueError("Relecture croisée manquante : "+r["id"])
    if len(qs)<40 or len(ts)<15:raise ValueError("Quotas totaux")
    if any(q.get("origine") not in {"humain","ia_relue"} for q in qs) or sum(q["origine"]=="ia_relue" for q in qs)>len(qs)//4:raise ValueError("Quota de questions IA dépassé ou origine non validée")
    c=collections.Counter(q["type"] for q in qs)
    if any(c[t]<6 for t in ["parametre","defaut","exception","reformulation","inexistant"]) or c["comparaison"]<5:raise ValueError("Quotas par type")
    if sum(t["difficulte"]=="difficile" for t in ts)<5:raise ValueError("Au moins 5 tâches difficiles")
    ecrire(ROOT/"data/questions.jsonl",qs);ecrire(ROOT/"data/taches.jsonl",ts)
if __name__=="__main__":main()
