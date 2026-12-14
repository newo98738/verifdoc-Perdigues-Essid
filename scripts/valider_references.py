"""Validation technique des propositions; ne remplace pas l'écriture et la relecture humaines."""
import argparse,sys,importlib.metadata
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.verifdoc.common import ROOT,lire,ecrire
from src.bac_a_sable import executer_python
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--taches",type=Path,default=ROOT/"data/propositions_A/taches_A.jsonl")
    p.add_argument("--references",type=Path,default=ROOT/"tests/references_A.jsonl")
    p.add_argument("--sortie",type=Path,default=ROOT/"resultats/references_A.jsonl")
    a=p.parse_args()
    v=importlib.metadata.version("more-itertools")
    if v!="11.2.1":raise ValueError("Version installée "+v+" != 11.2.1")
    taches=lire(a.taches)
    ts={r["id"]:r for r in taches}
    references=lire(a.references)
    ids_references={r["id"] for r in references}
    if not ts or len(ts)!=len(taches) or len(ids_references)!=len(references) or ids_references!=set(ts):
        raise ValueError("Il faut exactement une solution de référence par tâche et des identifiants uniques")
    out=[]
    for r in references:
        x=executer_python(r["code"],ts[r["id"]]["tests"]);out.append({"tid":r["id"],"reussi":x["ok"],"preuve":x})
        print(r["id"],x["ok"])
    ecrire(a.sortie,out)
    if not all(x["reussi"] for x in out):raise SystemExit(1)
if __name__=="__main__":main()
