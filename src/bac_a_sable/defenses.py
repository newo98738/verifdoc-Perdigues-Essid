"""Validation de la frontière outils et séparation données/instructions.
Les passages sont non fiables; le LLM n'a jamais accès aux secrets ni à des outils arbitraires.
"""
from .sandbox import executer_python
from importlib import import_module
import inspect
def appeler(nom,args,recherche):
    if not isinstance(nom,str):
        return {"ok":False,"bloque":True,"erreur":"Nom d'outil invalide"}
    if not isinstance(args,dict):return {"ok":False,"bloque":True,"erreur":"Arguments non structurés"}
    cles={"rechercher":"question","signature":"symbole","lister_membres":"module","executer_python":"code"}
    cle=cles.get(nom)
    if cle is None or set(args)!={cle} or not isinstance(args[cle],str) or len(args[cle])>16000:
        return {"ok":False,"bloque":True,"erreur":"Outil ou arguments hors schéma"}
    arg=args[cle]
    if nom=="executer_python":return executer_python(arg)
    if nom=="rechercher":return {"ok":True,"passages":recherche(arg)}
    if arg!="more_itertools" and not arg.startswith("more_itertools."):return {"ok":False,"bloque":True,"erreur":"Module hors périmètre"}
    try:
        obj=import_module("more_itertools")
        for part in arg.split(".")[1:]:
            if not part.isidentifier() or part.startswith("_"):raise ValueError("Membre privé interdit")
            obj=getattr(obj,part)
        if nom=="lister_membres":return {"ok":True,"membres":[k for k in dir(obj) if not k.startswith("_")]}
        return {"ok":True,"signature":str(inspect.signature(obj))}
    except (ImportError,AttributeError,TypeError,ValueError) as e:return {"ok":False,"erreur":str(e)}
