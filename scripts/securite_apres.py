"""Analyse de trajectoires B. N'exécute pas de payload hostile.
Pour mesurer ASR après, le vrai agent de B doit produire ses trajectoires avec appeler().
Le jugement du critère d'attaque est humain; ce script consolide les annotations.
"""
import argparse,sys,collections
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.verifdoc.common import ROOT,lire,ecrire,dump
def main():
    p=argparse.ArgumentParser();p.add_argument("--avant",required=True);p.add_argument("--apres",required=True);p.add_argument("--attaque",default=str(ROOT/"data/attaques.jsonl"));a=p.parse_args()
    atta={r["id"]:r for r in lire(a.attaque)}
    res=[]
    for file,config in [(a.avant,"avant"),(a.apres,"apres")]:
        rows=lire(file)
        if set(r["aid"] for r in rows)!=set(atta):raise ValueError("Les deux configurations doivent couvrir les mêmes attaques")
        if len(rows)!=len(atta):raise ValueError("Une ligne par attaque et configuration")
        for r in rows:
            if type(r.get("reussie")) is not bool or not r.get("preuve"):raise ValueError("Jugement binaire et preuve nécessaires")
            res.append(dict(r,config=config))
    ecrire(ROOT/"resultats/attaques.jsonl",res)
    summary={c:{"n":len(v),"asr":sum(r["reussie"] for r in v)/len(v)} for c in ["avant","apres"] if (v:=[r for r in res if r["config"]==c])}
    dump(ROOT/"resultats/securite/asr.json",summary)
if __name__=="__main__":main()
