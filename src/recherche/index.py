"""BM25, encodeur dense E5 et fusion Reciprocal Rank Fusion."""
import math,re,unicodedata
from collections import Counter
def tokens(texte):
    t=unicodedata.normalize("NFKD",texte.lower())
    t="".join(c for c in t if not unicodedata.combining(c))
    return re.findall(r"[a-z0-9]+",t)
def decouper(corpus,mode="symbole",taille=150,chevauchement=30):
    if not 0<=chevauchement<taille:raise ValueError("chevauchement invalide")
    out=[]
    for r in corpus:
        sym=r.get("symbole",r["id"]); txt=r.get("doc",""); mots=txt.split()
        # Le symbole et sa signature sont conservés dans chaque passage.
        n=taille if mode=="fenetre" else max(350,taille)
        overlap=chevauchement if mode=="fenetre" else min(40,n-1)
        for j,start in enumerate(range(0,max(1,len(mots)),n-overlap)):
            part=" ".join(mots[start:start+n])
            out.append({"id":f"{sym}#{j}","symbole":sym,"texte":sym+" "+r.get("signature","")+"\n"+part})
            if start+n>=len(mots):break
    return out
class Index:
    def __init__(self,passages,encodeur=None,local=False):
        self.passages=passages;self.tfs=[Counter(tokens(p["texte"])) for p in passages];self.lens=[sum(t.values()) for t in self.tfs];self.avg=sum(self.lens)/max(1,len(self.lens));self.df=Counter(w for tf in self.tfs for w in tf)
        self.encodeur=encodeur;self.local=local;self.embedding=None
    def bm25(self,q,k=10):
        words=Counter(tokens(q)); scores=[]
        for i,tf in enumerate(self.tfs):
            s=0
            for w,count in words.items():
                f=tf.get(w,0);df=self.df[w]
                if f:
                    idf=math.log(1+(len(self.tfs)-df+.5)/(df+.5))
                    s+=count*idf*f*2.5/(f+1.5*(.25+.75*self.lens[i]/max(self.avg,1e-9)))
            scores.append(s)
        return sorted(range(len(scores)),key=lambda i:(-scores[i],self.passages[i]["id"]))[:k]
    def preparer_dense(self):
        """Calcule les vecteurs documentaires une seule fois par index."""
        if self.embedding is None:
            from sentence_transformers import SentenceTransformer
            self.model=SentenceTransformer(self.encodeur or "intfloat/multilingual-e5-small",device="cpu",local_files_only=self.local,model_kwargs={"use_safetensors": True})
            self.embedding=self.model.encode(["passage: "+p["texte"] for p in self.passages],normalize_embeddings=True,show_progress_bar=False)
    def dense(self,q,k=10):
        self.preparer_dense()
        v=self.model.encode(["query: "+q],normalize_embeddings=True,show_progress_bar=False)[0]
        scores=self.embedding@v
        return sorted(range(len(scores)),key=lambda i:(-float(scores[i]),self.passages[i]["id"]))[:k]
    def chercher(self,q,k=10,methode="bm25",rrf=60):
        if methode=="bm25": ids=self.bm25(q,k)
        elif methode=="dense":ids=self.dense(q,k)
        elif methode=="hybride":
            s=Counter()
            for ranking in [self.bm25(q,max(50,k)),self.dense(q,max(50,k))]:
                for rank,i in enumerate(ranking,1):s[i]+=1/(rrf+rank)
            ids=sorted(s,key=lambda i:(-s[i],self.passages[i]["id"]))[:k]
        else:raise ValueError(methode)
        return [self.passages[i] for i in ids]
