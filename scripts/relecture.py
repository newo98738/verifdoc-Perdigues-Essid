"""Contrôle structurel et inventaire de relecture, sans prétendre à une validation humaine."""
import argparse,sys,collections,ast
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.verifdoc.common import ROOT,lire,dump
def main():
    p=argparse.ArgumentParser();p.add_argument("--questions",required=True);p.add_argument("--taches",required=True);p.add_argument("--sortie",default=str(ROOT/"integration/relecture.json"));a=p.parse_args()
    qs=lire(a.questions);ts=lire(a.taches);ids={r["id"] for r in lire(ROOT/"data/corpus/more_itertools.jsonl")}
    erreurs=[]
    for q in qs:
        if q["type"]=="inexistant" and q["preuves"]:erreurs.append([q["id"],"inexistant avec preuve"])
        for b in q["preuves"]:
            if b["symbole"] not in ids:erreurs.append([q["id"],"preuve absente"])
    for t in ts:
        try:tree=ast.parse(t["tests"])
        except SyntaxError:erreurs.append([t["id"],"tests invalides"]);continue
        if not any(isinstance(node,ast.Assert) and not isinstance(node.test,ast.Constant) for node in ast.walk(tree)):erreurs.append([t["id"],"assert non significatif"])
    for group in (qs,ts):
        if len({r["id"] for r in group})!=len(group):erreurs.append(["IDs","doublons"])
    counts=collections.Counter(q["type"] for q in qs);quota={k:n for k,n in [(x,6) for x in ["parametre","defaut","exception","reformulation","inexistant"]]+[("comparaison",5)] if counts[k]<n}
    ia=sum(q.get("origine")!="humain" for q in qs)
    dump(a.sortie,{"n_questions":len(qs),"n_taches":len(ts),"par_type":dict(counts),"quota_non_atteint":quota,"n_difficiles":sum(t.get("difficulte")=="difficile" for t in ts),"questions_non_humaines":ia,"max_ia":len(qs)//4,"erreurs_structurelles":erreurs,"relecture_humaine_reste":[q["id"] for q in qs+ts if not q.get("verifie_par")],"note":"Aucun champ modifié automatiquement."})
if __name__=="__main__":main()
