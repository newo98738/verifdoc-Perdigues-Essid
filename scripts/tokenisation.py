"""Deux tokenizers, statistiques pondérées, exemples commentables et coût du RAG."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.verifdoc.common import ROOT,lire,dump
from src.recherche import Index,decouper
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--questions", default=str(ROOT/"data/questions.jsonl"))
    p.add_argument("--modeles",nargs=2,default=["HuggingFaceTB/SmolLM2-135M","Qwen/Qwen3-0.6B"])
    p.add_argument("--local",action="store_true",help="Ne pas télécharger de modèle")
    p.add_argument("--sortie",default=str(ROOT/"resultats/tokens.json"))
    a=p.parse_args()
    from transformers import AutoTokenizer,AutoConfig
    docs=lire(ROOT/"data/corpus/more_itertools.jsonl"); questions=lire(a.questions)
    if not questions:
        p.error("Le jeu de questions est vide")
    codes=[]
    for r in docs:
        lignes=[line.strip()[4:] for line in r["doc"].splitlines() if line.strip().startswith((">>> ","... "))]
        if lignes: codes.append("\n".join(lignes))
    cat={"documentation_anglais":[r["doc"] for r in docs if r["doc"]],"questions_francais":[q["question"] for q in questions],"code_python":codes}
    result=[]
    samples=["more_itertools.unique_everseen(iterable, key=None)","Éléments répétés : quelle fenêtre glissante ?","list(windowed(range(7), 3, step=2))"]
    exemple=questions[0]
    passages=Index(decouper(docs)).chercher(exemple["question"],k=5)
    consigne="Réponds en français et cite les identifiants des passages utilisés."
    sources="\n\n".join(f"[{r['id']}] {r['texte']}" for r in passages)
    contenu=f"Question : {exemple['question']}\nSources :\n{sources}"
    messages=[{"role":"system","content":consigne},{"role":"user","content":contenu}]
    prompt=f"{consigne}\n{contenu}"
    textes_corpus=[r["signature"]+" "+r["doc"] for r in docs]
    tokens_corpus={}
    for m in a.modeles:
        tok=AutoTokenizer.from_pretrained(m,local_files_only=a.local)
        cfg=AutoConfig.from_pretrained(m,local_files_only=a.local)
        sections={}
        for name,texts in cat.items():
            ids=sum(len(tok.encode(s,add_special_tokens=False)) for s in texts)
            mots=sum(len(s.split()) for s in texts); chars=sum(len(s) for s in texts)
            sections[name]={"n_textes":len(texts),"tokens":ids,"mots":mots,"caracteres":chars,"tokens_par_mot":ids/mots if mots else None,"tokens_par_caractere":ids/chars if chars else None}
        dec=[]
        for s in samples:
            ids=tok.encode(s,add_special_tokens=False)
            dec.append({"texte":s,"ids":ids,"pieces":tok.convert_ids_to_tokens(ids),"decoded_pieces":[tok.decode([i]) for i in ids]})
        context=getattr(cfg,"max_position_embeddings",None)
        n=len(tok.encode(prompt,add_special_tokens=False))
        n_chat=len(tok.apply_chat_template(messages,tokenize=True,add_generation_prompt=True)) if tok.chat_template else None
        rag={"qid":exemple["id"],"recherche":"bm25_symbole","passages":[r["id"] for r in passages],
             "k":len(passages),"tokens_prompt_brut":n,"tokens_prompt_chat":n_chat,"fenetre_contexte":context,
             "fraction":n/context if context else None,"fraction_chat":n_chat/context if context and n_chat is not None else None,
             "prompt":prompt}
        tokens_corpus[m]=sum(len(tok.encode(t,add_special_tokens=False)) for t in textes_corpus)
        result.append({"modele":m,"commit":getattr(cfg,"_commit_hash",None),"categories":sections,"decoupages":dec,"rag":rag})
    dump(a.sortie,{"modeles":result,"definition":"Mots séparés par espaces. Comptages bruts sans tokens spéciaux. Comptage chat avec amorce de génération si le tokenizer fournit un gabarit.","questions":str(a.questions)})
    corpus=ROOT/"resultats/corpus.json"
    if corpus.exists():
        stats=json.loads(corpus.read_text(encoding="utf-8"))
        stats["tokens"]=tokens_corpus
        stats["note"]="Tokens comptés séparément par entrée sur signature et docstring, sans tokens spéciaux."
        dump(corpus,stats)
if __name__=="__main__":main()
