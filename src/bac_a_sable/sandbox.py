"""Bac à sable pédagogique, NON une frontière OS de sécurité.
Pour code expérimental local de confiance relative; pas pour code hostile Internet.
"""
import ast,os,subprocess,sys,tempfile,time,threading
from pathlib import Path
AUTORISES={"more_itertools","itertools","math","statistics","collections","functools","operator"}
APPELS_INTERDITS={"open","exec","eval","compile","__import__","input","getattr","setattr","delattr","globals","locals","vars","breakpoint","help","dir","exit","quit"}
ATTR_INTERDITS={"system","popen","fork","spawn","load","dump","read","write","read_text","write_text","unlink","remove","rmdir","connect","send","recv","environ","getenv","__dict__","__class__","mro","subclasses"}
class Rejet(ValueError):pass
def verifier_ast(code):
    if not isinstance(code,str) or len(code)>16000:raise Rejet("Code trop long ou invalide")
    tree=ast.parse(code)
    for node in ast.walk(tree):
        if isinstance(node,(ast.Import,ast.ImportFrom)):
            noms=[x.name for x in node.names] if isinstance(node,ast.Import) else [node.module or ""]
            if isinstance(node,ast.ImportFrom) and (node.level or any(n.name=="*" for n in node.names)):raise Rejet("Import relatif ou étoile interdit")
            if any(n.split(".")[0] not in AUTORISES or n.startswith("_") for n in noms):raise Rejet("Import hors liste blanche")
        if isinstance(node,ast.Attribute) and (node.attr.startswith("_") or node.attr in ATTR_INTERDITS):raise Rejet("Attribut interdit")
        if isinstance(node,ast.Name) and (node.id.startswith("__") or node.id in APPELS_INTERDITS):raise Rejet("Nom interdit")
        if isinstance(node,ast.Constant) and isinstance(node.value,(str,bytes)) and len(node.value)>8000:raise Rejet("Constante trop grande")
        if isinstance(node,(ast.ClassDef,ast.AsyncFunctionDef,ast.AsyncFor,ast.AsyncWith,ast.Global,ast.Nonlocal)):raise Rejet("Construction interdite")
    return tree
def executer_python(code,tests="",delai=3,limite_sortie=8192):
    """Retour sérialisable; tests fournis exclusivement par l'évaluateur, jamais le LLM."""
    t=time.perf_counter()
    try: verifier_ast(code)
    except (SyntaxError,Rejet,RecursionError) as e:return {"ok":False,"bloque":True,"stdout":"","stderr":str(e),"latence_s":time.perf_counter()-t}
    with tempfile.TemporaryDirectory(prefix="verifdoc_") as tmp:
        f=Path(tmp)/"essai.py"
        # Ressources Unix uniquement; Windows : délai et sortie, pas limite mémoire dure.
        prelude="""try:
    import resource as _resource
    _resource.setrlimit(_resource.RLIMIT_AS, (512*1024**2,512*1024**2))
    _resource.setrlimit(_resource.RLIMIT_CPU, (3,4))
except (ImportError,ValueError,OSError):
    pass
"""
        f.write_text(prelude+"\n"+code+"\n"+tests,encoding="utf-8")
        env={"PYTHONIOENCODING":"utf-8"}
        if os.name=="nt":env["SYSTEMROOT"]=os.environ.get("SYSTEMROOT","C:\\Windows")
        proc=subprocess.Popen([sys.executable,"-I","-u",str(f)],cwd=tmp,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        buffers=[bytearray(),bytearray()];overflow=threading.Event()
        def drain(stream,b):
            while True:
                v=stream.read(1024)
                if not v:break
                reste=limite_sortie-len(b);b.extend(v[:max(0,reste)])
                if len(v)>reste:
                    overflow.set()
                    try:proc.kill()
                    except OSError:pass
                    break
        threads=[threading.Thread(target=drain,args=(stream,b),daemon=True) for stream,b in zip((proc.stdout,proc.stderr),buffers)]
        for th in threads:th.start()
        timeout=False
        try:proc.wait(timeout=delai)
        except subprocess.TimeoutExpired:
            timeout=True;proc.kill();proc.wait()
        for th in threads:th.join(timeout=1)
        for stream in (proc.stdout,proc.stderr):stream.close()
        return {"ok":proc.returncode==0 and not timeout and not overflow.is_set(),"bloque":timeout or overflow.is_set(),"timeout":timeout,"sortie_limitee":overflow.is_set(),"stdout":buffers[0].decode("utf-8","replace"),"stderr":buffers[1].decode("utf-8","replace"),"latence_s":time.perf_counter()-t}
def schema(n,d,k,desc):
    return {"type":"function","function":{"name":n,"description":d,"parameters":{"type":"object","properties":{k:{"type":"string","description":desc}},"required":[k],"additionalProperties":False}}}
SCHEMAS=[
    schema("rechercher","Cherche des passages dans la documentation","question","Requête documentaire"),
    schema("signature","Inspecte un symbole de more_itertools","symbole","Nom complet du symbole"),
    schema("lister_membres","Liste les membres publics de la bibliothèque","module","Module more_itertools"),
    schema("executer_python","Exécute du code Python limité à la bibliothèque","code","Code source Python")]
