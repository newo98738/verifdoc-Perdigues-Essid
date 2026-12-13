"""Inférence locale avant/après sur le test figé, après entraînement distant éventuel."""
import argparse,sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.verifdoc.common import ROOT,lire,ecrire
def main():
    p=argparse.ArgumentParser();p.add_argument("--modele",default="HuggingFaceTB/SmolLM2-360M-Instruct");p.add_argument("--adapter",required=True);p.add_argument("--test",default=str(ROOT/"data/lora/test.jsonl"));p.add_argument("--local",action="store_true");a=p.parse_args()
    import torch,time
    from transformers import AutoModelForCausalLM,AutoTokenizer
    from peft import PeftModel
    tok=AutoTokenizer.from_pretrained(a.modele,local_files_only=a.local);m=AutoModelForCausalLM.from_pretrained(a.modele,local_files_only=a.local).to("cpu")
    if tok.pad_token_id is None:tok.pad_token=tok.eos_token
    test=lire(a.test)
    if len(test)<30:raise ValueError("30 exemples de test nécessaires")
    def evaluer(model,config):
        model.eval();rows=[]
        with torch.no_grad():
            for j,r in enumerate(test):
                ids=tok.apply_chat_template(r["messages"][:-1],tokenize=True,add_generation_prompt=True,return_tensors="pt");t=time.perf_counter()
                out=model.generate(ids,attention_mask=torch.ones_like(ids),max_new_tokens=256,do_sample=False,pad_token_id=tok.pad_token_id)
                rows.append({"id":f"L{j+1:03}","config":config,"sortie":tok.decode(out[0,ids.shape[1]:],skip_special_tokens=True),"latence_s":time.perf_counter()-t,"device":"cpu"})
        return rows
    a0=evaluer(m,"avant_lora");ecrire(ROOT/"resultats/format.jsonl",a0)
    m=PeftModel.from_pretrained(m,a.adapter);ecrire(ROOT/"resultats/format.jsonl",a0+evaluer(m,"apres_lora"))
if __name__=="__main__":main()
