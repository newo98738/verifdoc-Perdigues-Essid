from pathlib import Path
import argparse,json,re,hashlib,collections
ROOT=Path(__file__).resolve().parents[1]
def read(p): return [json.loads(l) for l in p.read_text(encoding='utf-8').splitlines() if l.strip()]
def write(p, rows):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows),encoding='utf-8')
parser=argparse.ArgumentParser(description="Nettoie le corpus du kit et prépare les propositions A.")
parser.add_argument("--corpus-seul",action="store_true",help="Recalcule le corpus et ses statistiques.")
args=parser.parse_args()
source=ROOT/'data/propositions_A/corpus_source.jsonl'
rows=read(source); clean=[]; seen=set()
for r in rows:
    if not r.get('id') or r['id'] in seen: continue
    seen.add(r['id'])
    d=dict(r)
    for k in ['doc','signature']:
        d[k]=re.sub(r' at 0x[0-9a-fA-F]+(?=>)', '', str(d.get(k,'')).replace('\r\n','\n').strip())
    d['symbole']=d['id']
    clean.append(d)
write(ROOT/'data/corpus/more_itertools.jsonl',clean)
stats={'enregistrements_source':len(rows),'symboles':len(clean),'mots':sum(len((x['signature']+' '+x['doc']).split()) for x in clean),'caracteres':sum(len(x['signature']+' '+x['doc']) for x in clean),'sha256_source':hashlib.sha256(source.read_bytes()).hexdigest(),'tokens':None,'note':'Tokens calculés séparément par scripts/tokenisation.py.'}
sortie_stats=ROOT/'resultats/corpus.json'
sortie_stats.parent.mkdir(parents=True,exist_ok=True)
sortie_stats.write_text(json.dumps(stats,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
if args.corpus_seul:
    print(json.dumps(stats,ensure_ascii=False))
    raise SystemExit(0)
q=[
('parametre','Dans chunked, quel est le rôle de strict ?', ['chunked'],'strict=True provoque ValueError si le dernier groupe est incomplet.'),
('parametre','Que contrôle step dans windowed ?', ['windowed'],'Le nombre de positions entre deux fenêtres successives.'),
('parametre','Que change levels dans collapse ?', ['collapse'],'Limite le nombre de niveaux imbriqués aplatis.'),
('defaut','Quelle valeur remplit une fenêtre incomplète avec windowed par défaut ?', ['windowed'],'None.'),
('defaut','Que renvoie only pour un itérable vide sans argument default ?', ['only'],'None.'),
('defaut','Quel est le comportement par défaut de chunked pour un dernier groupe trop court ?', ['chunked'],'Le dernier groupe est renvoyé, même incomplet.'),
('exception','Quelle exception first([]) lève-t-elle sans valeur de secours ?', ['first'],'ValueError.'),
('exception','Quelle exception one([1, 2]) lève-t-elle par défaut ?', ['one'],'ValueError.'),
('exception','Que se passe-t-il si strictly_n reçoit trop peu d’éléments et que le résultat est entièrement consommé ?', ['strictly_n'],'ValueError par défaut.'),
('reformulation','Je veux supprimer les doublons en conservant la première occurrence, même si les répétitions sont éloignées.', ['unique_everseen'],'Utiliser unique_everseen, qui conserve l’ordre des premières occurrences.'),
('reformulation','Comment séparer les valeurs selon un prédicat en deux itérateurs, faux puis vrai ?', ['partition'],'Utiliser partition(pred, iterable).'),
('reformulation','Comment récupérer les n premières valeurs d’un flux sous forme de liste, même si le flux est plus court ?', ['take'],'Utiliser take(n, iterable).'),
('inexistant','Comment fonctionne more_itertools.chunked_padded ?', [],'Cette fonction n’existe pas dans le corpus de la version 11.2.1.'),
('inexistant','À quoi sert le paramètre reverse de more_itertools.windowed ?', [],'Ce paramètre n’existe pas dans la signature documentée.'),
('inexistant','Quel est le rôle de more_itertools.collapse_all ?', [],'Cette fonction n’existe pas dans le corpus de la version 11.2.1.'),
('comparaison','Quelle différence entre flatten et collapse ?', ['flatten','collapse'],'flatten aplatit un niveau ; collapse peut aplatir plusieurs niveaux.'),
('comparaison','Quelle différence entre only et one pour une entrée vide ?', ['only','one'],'only renvoie default ; one lève ValueError par défaut.'),
('comparaison','Quelle différence entre divide et distribute pour répartir les éléments ?', ['divide','distribute'],'divide donne des blocs contigus ; distribute répartit en alternance.'),
('parametre','Que fait incomplete="ignore" dans grouper ?', ['grouper'],'Le dernier groupe incomplet est ignoré.'),
('reformulation','Je souhaite extraire les trois dernières valeurs d’un flux sans conserver son intégralité.', ['tail'],'Utiliser tail(3, iterable).')
]
qs=[]
for i,(typ,question,syms,ans) in enumerate(q,1):
    qs.append(dict(id=f'QA{i:02}',question=question,type=typ,preuves=[{'symbole':'more_itertools.'+s} for s in syms],reponse_attendue=ans,symboles_attendus=['more_itertools.'+s for s in syms],auteur='A',verifie_par='',origine='ia_a_relire'))
write(ROOT/'data/propositions_A/questions_A.jsonl',qs)
tasks=[
('lots(xs, n) : retourner une liste de listes contenant les éléments par groupes d’au plus n.', 'assert lots([1,2,3,4,5],2)==[[1,2],[3,4],[5]]\nassert lots([],3)==[]\nassert lots(iter([1,2]),3)==[[1,2]]', ['chunked'],'facile','def lots(xs,n):\n    return list(mi.chunked(xs,n))'),
('sans_doublons(xs) : supprimer les répétitions globales, conserver l’ordre des premières occurrences.', 'assert sans_doublons([3,1,3,2,1])==[3,1,2]\nassert sans_doublons([])==[]\nassert sans_doublons([0,False,1])==[0,1]', ['unique_everseen'],'facile','def sans_doublons(xs):\n    return list(mi.unique_everseen(xs))'),
('alterner(a,b) : retourner une liste alternant les deux flux jusqu’à épuisement des deux.', 'assert alterner([1,2,3],[10])==[1,10,2,3]\nassert alterner([], [5,6])==[5,6]\nassert alterner([],[])==[]', ['roundrobin'],'moyen','def alterner(a,b):\n    return list(mi.roundrobin(a,b))'),
('fenetres(xs,n) : retourner une liste de tuples de largeur n ; si le flux non vide est trop court, compléter avec None.', 'assert fenetres([1,2,3,4],2)==[(1,2),(2,3),(3,4)]\nassert fenetres([1],3)==[(1,None,None)]\nassert fenetres([1,2],1)==[(1,),(2,)]',['windowed'],'moyen','def fenetres(xs,n):\n    return list(mi.windowed(xs,n))'),
('selection(xs,n) : supprimer les doublons globaux puis renvoyer au plus n premières valeurs sous forme de liste.', 'assert selection([4,4,1,3,1],2)==[4,1]\nassert selection([7,7],4)==[7]\nassert selection([1,2],0)==[]',['unique_everseen','take'],'difficile','def selection(xs,n):\n    return mi.take(n,mi.unique_everseen(xs))'),
('aplatir_lots(xs,n) : aplatir récursivement les structures imbriquées, puis former des lots de taille n ou moins. Les chaînes restent indivisibles.', 'assert aplatir_lots([1,[2,[3]],"ab"],3)==[[1,2,3],["ab"]]\nassert aplatir_lots([],2)==[]\nassert aplatir_lots([[1]],1)==[[1]]',['collapse','chunked'],'difficile','def aplatir_lots(xs,n):\n    return list(mi.chunked(mi.collapse(xs),n))'),
('repartir(xs,n) : supprimer les doublons globaux puis répartir en n listes contiguës équilibrées, y compris les groupes vides.', 'assert repartir([1,1,2,3,4,5],2)==[[1,2,3],[4,5]]\nassert repartir([3],3)==[[3],[],[]]\nassert repartir([],2)==[[],[]]',['unique_everseen','divide'],'difficile','def repartir(xs,n):\n    return [list(g) for g in mi.divide(n,mi.unique_everseen(xs))]'),
('separer_pairs(xs) : renvoyer (liste des impairs sans doublons consécutifs, liste des pairs sans doublons consécutifs), en conservant l’ordre.', 'assert separer_pairs([1,2,1,3,2,4])==([1,3],[2,4])\nassert separer_pairs([])==([],[])\nassert separer_pairs([3,3,5,3])==([3,5,3],[])',['partition','unique_justseen'],'difficile','def separer_pairs(xs):\n    a,b=mi.partition(lambda x:x%2==0,xs)\n    return list(mi.unique_justseen(a)),list(mi.unique_justseen(b))')
]
t=[]; ref=[]
for i,(e,tests,s,d,c) in enumerate(tasks,1):
    tid=f'TA{i:02}'; t.append(dict(id=tid,enonce='Écrire une fonction '+e,tests=tests,symboles_utiles=['more_itertools.'+n for n in s],difficulte=d,auteur='A',verifie_par=''))
    ref.append({'id':tid,'code':'import more_itertools as mi\n'+c})
write(ROOT/'data/propositions_A/taches_A.jsonl',t);write(ROOT/'tests/references_A.jsonl',ref)
print(json.dumps(stats,ensure_ascii=False)); print(collections.Counter(x['type'] for x in qs))
