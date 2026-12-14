import argparse,time,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.recherche import Index,decouper
from src.verifdoc.common import ROOT,lire,ecrire
def main():
    p=argparse.ArgumentParser();p.add_argument("--questions",default=str(ROOT/"data/questions.jsonl"));p.add_argument("--sortie",default=str(ROOT/"resultats/recherche.jsonl"));p.add_argument("--methodes",nargs="+",choices=["bm25","dense","hybride"],default=["bm25","dense","hybride"]);p.add_argument("--local",action="store_true");p.add_argument("--k",type=int,default=10);a=p.parse_args()
    if a.k<10: p.error("k doit être >=10 selon le sujet")
    corpus=lire(ROOT/"data/corpus/more_itertools.jsonl");qs=lire(a.questions); out=[]
    if not qs:
        p.error("Le jeu de questions est vide")
    for mode in ["symbole","fenetre"]:
        ix=Index(decouper(corpus,mode),local=a.local)
        for meth in a.methodes:
            if meth in {"dense","hybride"}:
                # La latence par question exclut le chargement du modèle et l'indexation.
                ix.preparer_dense()
            for q in qs:
                t=time.perf_counter();ps=ix.chercher(q["question"],a.k,meth);out.append({"qid":q["id"],"config":f"{meth}_{mode}","passages":ps,"latence_s":time.perf_counter()-t})
            # Checkpoint de résultats réels; configuration suivante peut échouer sans les perdre.
            ecrire(a.sortie,out)
            print(f"{meth}_{mode} : {len(qs)} questions",flush=True)
if __name__=="__main__":main()
