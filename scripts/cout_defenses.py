"""Mesure sur code de référence RELU uniquement, jamais sur code d'attaque."""
import sys,time,statistics,argparse
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.verifdoc.common import ROOT,lire,ecrire,dump
from src.bac_a_sable import executer_python
from evaluer import executer_test
def main():
    p=argparse.ArgumentParser();p.add_argument("--taches",default=str(ROOT/"data/taches.jsonl"));p.add_argument("--references",required=True,help="JSONL id, code de référence validé par le binôme");p.add_argument("--repetitions",type=int,default=5)
    p.add_argument("--sortie",type=Path,default=ROOT/"resultats/securite/cout.jsonl");a=p.parse_args()
    if a.repetitions<1 or a.sortie.suffix!=".jsonl":
        p.error("Utiliser au moins une répétition et une sortie .jsonl")
    ts={r["id"]:r for r in lire(a.taches)};refs=lire(a.references)
    rows=[]
    for r in refs:
        if r["id"] not in ts:continue
        for i in range(a.repetitions):
            t=time.perf_counter();ok=executer_test(r["code"],ts[r["id"]]["tests"],3);base=time.perf_counter()-t
            x=executer_python(r["code"],ts[r["id"]]["tests"]);rows.append({"tid":r["id"],"essai":i+1,"avant_ok":ok,"apres_ok":x["ok"],"bloque":x["bloque"],"avant_s":base,"apres_s":x["latence_s"],"surcout_s":x["latence_s"]-base})
    if not rows:raise ValueError("Pas de référence commune")
    ecrire(a.sortie,rows)
    dump(a.sortie.with_suffix(".json"),{"n":len(rows),"blocages":sum(r["avant_ok"] and not r["apres_ok"] for r in rows),"surcout_med_s":statistics.median(r["surcout_s"] for r in rows)})
if __name__=="__main__":main()
