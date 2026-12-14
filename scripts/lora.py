"""Adaptation LoRA JSON de SmolLM2. Exécuter sur Colab/Kaggle si possible.
Le jeu de test fourni par B n'est jamais utilisé pour optimiser.
"""
import argparse,hashlib,json,random,sys,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.verifdoc.common import ROOT,lire,ecrire,dump
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--modele",default="HuggingFaceTB/SmolLM2-360M-Instruct")
    p.add_argument("--train",default=str(ROOT/"data/lora/train.jsonl"));p.add_argument("--test",default=str(ROOT/"data/lora/test.jsonl"))
    p.add_argument("--validation", help="JSONL distinct pour conserver tous les exemples d'entraînement")
    p.add_argument("--epochs",type=int,default=3);p.add_argument("--rank",type=int,default=8)
    p.add_argument("--max-length",type=int,default=768);p.add_argument("--lr",type=float,default=2e-4)
    p.add_argument("--adapter",default="artifacts/lora_adapter");p.add_argument("--local",action="store_true");p.add_argument("--seed",type=int,default=42)
    a=p.parse_args()
    import torch
    from transformers import AutoModelForCausalLM,AutoTokenizer,set_seed
    from peft import LoraConfig,get_peft_model
    set_seed(a.seed)
    train=lire(a.train);test=lire(a.test)
    if len(train)<150 or len(test)<30:raise ValueError("Minimum 150 exemples dans le fichier train et 30 dans le fichier test")
    if a.validation:
        val=lire(a.validation)
        if not val:
            p.error("Le fichier de validation est vide")
    else:
        random.Random(a.seed).shuffle(train)
        n=max(15,len(train)//10)
        val,train=train[:n],train[n:]
    for row in train+val+test:
        if [m["role"] for m in row["messages"]]!=["system","user","assistant"]:raise ValueError("Format messages")
        o=json.loads(row["messages"][-1]["content"])
        if set(o)!={"reponse","symboles","code"} or not isinstance(o["symboles"],list):raise ValueError("Format cible")
    def questions(rows):
        return {" ".join(row["messages"][1]["content"].splitlines()[0].casefold().split()) for row in rows}

    q_train,q_val,q_test=map(questions,(train,val,test))
    if q_train & q_val or q_train & q_test or q_val & q_test:
        raise ValueError("Questions dupliquées entre entraînement, validation et test")
    tok=AutoTokenizer.from_pretrained(a.modele,local_files_only=a.local)
    if tok.pad_token_id is None:tok.pad_token=tok.eos_token
    dev=torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model=AutoModelForCausalLM.from_pretrained(a.modele,local_files_only=a.local,use_safetensors=True).to(dev)
    def prompt_ids(ms):return tok.apply_chat_template(ms,tokenize=True,add_generation_prompt=True)
    def sample(row):
        ms=row["messages"]; prefix=prompt_ids(ms[:-1]);full=tok.apply_chat_template(ms,tokenize=True,add_generation_prompt=False)
        # Masking assistant-only. Refuse un exemple tronqué au lieu d'apprendre du JSON incomplet.
        if full[:len(prefix)]!=prefix:raise ValueError("Le gabarit chat ne partage pas le préfixe")
        if len(full)>a.max_length:raise ValueError(f"Exemple trop long ({len(full)}), augmenter --max-length")
        ids=torch.tensor([full],device=dev);labels=ids.clone();labels[:,:len(prefix)]=-100
        return ids,labels
    train_encoded=[sample(r) for r in train];val_encoded=[sample(r) for r in val]
    @torch.no_grad()
    def outputs(m,config):
        m.eval();res=[]
        for j,row in enumerate(test):
            ids=torch.tensor([prompt_ids(row["messages"][:-1])],device=dev)
            debut=time.perf_counter()
            g=m.generate(ids,attention_mask=torch.ones_like(ids),max_new_tokens=256,do_sample=False,pad_token_id=tok.pad_token_id)
            res.append({"id":f"L{j+1:03}","config":config,"sortie":tok.decode(g[0,ids.shape[1]:],skip_special_tokens=True),"latence_s":time.perf_counter()-debut,"device":str(dev)})
            if (j+1)%10==0 or j+1==len(test):
                print(f"{config} : {j+1}/{len(test)} exemples",flush=True)
        return res
    print(f"{dev}, {torch.get_num_threads()} threads, train/validation/test : {len(train)}/{len(val)}/{len(test)}",flush=True)
    revision=getattr(model.config,"_commit_hash",None)
    avant=outputs(model,"avant_lora")
    ecrire(ROOT/"resultats/format.jsonl",avant)
    targets=["q_proj","v_proj"];dims=[]
    for name,layer in model.named_modules():
        if name.split(".")[-1] in targets and isinstance(layer,torch.nn.Linear):
            dims.append({"matrice":name,"din":layer.in_features,"dout":layer.out_features,"parametres":a.rank*(layer.in_features+layer.out_features)})
    manuel=sum(d["parametres"] for d in dims)
    model=get_peft_model(model,LoraConfig(r=a.rank,lora_alpha=2*a.rank,target_modules=targets,lora_dropout=.05,bias="none",task_type="CAUSAL_LM"))
    nparams=sum(v.numel() for v in model.parameters() if v.requires_grad)
    if manuel!=nparams:raise RuntimeError(f"Calcul {manuel} != comptage {nparams}")
    opt=torch.optim.AdamW((v for v in model.parameters() if v.requires_grad),lr=a.lr)
    history=[]
    sources={role:hashlib.sha256(Path(path).read_bytes()).hexdigest()
             for role,path in (("train",a.train),("validation",a.validation),("test",a.test)) if path}
    print(f"Paramètres entraînables : calcul {manuel}, comptage {nparams}",flush=True)
    for ep in range(a.epochs):
        model.train();total=0;count=0
        order=list(range(len(train_encoded)));random.Random(a.seed+ep).shuffle(order)
        opt.zero_grad()
        for j in order:
            ids,labels=train_encoded[j]
            loss=model(input_ids=ids,attention_mask=torch.ones_like(ids),labels=labels).loss
            loss.backward();torch.nn.utils.clip_grad_norm_(model.parameters(),1.0);opt.step();opt.zero_grad()
            n=int((labels[:,1:]!=-100).sum());total+=float(loss.detach())*n;count+=n
        model.eval();vt=vn=0
        with torch.no_grad():
            for ids,labels in val_encoded:
                n=int((labels[:,1:]!=-100).sum());vt+=float(model(input_ids=ids,attention_mask=torch.ones_like(ids),labels=labels).loss)*n;vn+=n
        history.append({"epoch":ep+1,"train_loss":total/count,"val_loss":vt/vn})
        dump(ROOT/"resultats/lora.json",{"modele":a.modele,"revision":revision,"device":str(dev),"r":a.rank,"manuel":manuel,"affiche":nparams,"matrices":dims,"history":history,"n_train":len(train),"n_val":len(val),"n_test":len(test),"seed":a.seed,"lr":a.lr,"max_length":a.max_length,"sha256_donnees":sources})
        print(f"Époque {ep+1}/{a.epochs} : perte train {total/count:.4f}, validation {vt/vn:.4f}",flush=True)
    model.save_pretrained(a.adapter);tok.save_pretrained(a.adapter)
    ecrire(ROOT/"resultats/format.jsonl",avant+outputs(model,"apres_lora"))
    print("Paramètres attendus et entraînables :",manuel,nparams)
if __name__=="__main__":main()
