"""Lot 3 — Quantification : deux quantifications du même modèle (Q4_K_M, Q8_0) avec Ollama.

    ollama pull qwen3:1.7b-q4_K_M
    ollama pull qwen3:1.7b-q8_0
    python scripts/quantification.py        # -> resultats/quant.jsonl (1 ligne par modèle) + resultats/quant_essais.jsonl

Mesure : débit (tokens/s), latence, mémoire occupée (/api/ps), pass@1 sur les tâches. Calcule aussi la mémoire attendue :
paramètres x bits par poids / 8 (poids) + cache KV (2 x couches x têtes KV x dim_tête x contexte x 2 octets, en fp16).
Les tailles sont en Go décimaux (1 Go = 10^9 octets), comme `ollama ps`.
"""
import argparse, json, pathlib, statistics, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import llm_commun as L

GO = 1e9
# bits par poids EFFECTIFS (blocs + échelles) des formats llama.cpp ; le calcul « naïf » utilise le nombre nominal.
BITS_EFFECTIFS = {"Q4_0": 4.5, "Q4_K_M": 4.85, "Q5_K_M": 5.7, "Q6_K": 6.56, "Q8_0": 8.5, "F16": 16.0}
BITS_NOMINAUX = {"Q4_0": 4, "Q4_K_M": 4, "Q5_K_M": 5, "Q6_K": 6, "Q8_0": 8, "F16": 16}


def infos_modele(modele):
    s = L.appel("/api/show", {"model": modele})
    mi, det = s.get("model_info", {}), s.get("details", {})
    ql = det.get("quantization_level", "?")
    params = mi.get("general.parameter_count")
    if not params:
        ps = det.get("parameter_size", "0B")
        params = float(ps[:-1]) * (1e9 if ps.endswith("B") else 1e6)
    def cle(suffixe, defaut=None):
        for k, v in mi.items():
            if k.endswith(suffixe):
                return v
        return defaut
    couches, kv = cle(".block_count"), cle(".attention.head_count_kv") or cle(".attention.head_count")
    dim_tete = cle(".attention.key_length") or (cle(".embedding_length") // cle(".attention.head_count"))
    return {"quantification": ql, "parametres": int(params), "couches": couches, "tetes_kv": kv, "dim_tete": dim_tete}


def taille_fichier(modele):
    for m in L.appel("/api/tags").get("models", []):
        if modele in (m.get("name"), m.get("model")):
            return m["size"]
    return None


def memoire_mesuree(modele):
    for m in L.appel("/api/ps").get("models", []):
        if modele in (m.get("name"), m.get("model")):
            return m["size"], m.get("size_vram", 0)
    return None, None


def mesurer(modele, taches, a):
    info = infos_modele(modele)
    ql = info["quantification"]
    L.decharger(modele)                                   # état propre : le modèle sera rechargé (mesure du chargement)
    essais, debits, lat = [], [], []
    chargement = None
    for tache in taches:
        for essai in range(a.essais):
            g = L.generer(modele, tache["enonce"], a.temperature, seed=essai, num_ctx=a.num_ctx)
            if chargement is None:
                chargement = g["chargement_s"]
            code = L.extraire_code(g["texte"])
            ok = L.evaluer.executer_test(code, tache["tests"], a.delai_test)
            essais.append({"tid": tache["id"], "config": f"{modele} T={a.temperature}", "essai": essai, "code": code,
                           "reussi": ok, "etapes": 1, "latence_s": round(g["total_s"], 3), "bloque": False,
                           "debit_tok_s": g["debit"]})
            if g["debit"]:
                debits.append(g["debit"])
            lat.append(g["total_s"])
            print(f"{modele} {tache['id']} essai {essai} -> {'OK' if ok else 'échec'} ({g['debit'] or 0:.1f} tok/s)", flush=True)
    size, vram = memoire_mesuree(modele)                  # modèle encore chargé après les générations
    par_tache = {}
    for e in essais:
        par_tache.setdefault(e["tid"], []).append(e["reussi"])
    p1 = sum(sum(v) / len(v) for v in par_tache.values()) / len(par_tache)
    p5 = sum(L.evaluer.pass_at_k(len(v), sum(v), 5) for v in par_tache.values()) / len(par_tache)
    poids_eff = info["parametres"] * BITS_EFFECTIFS.get(ql, 8) / 8
    poids_naif = info["parametres"] * BITS_NOMINAUX.get(ql, 8) / 8
    kv = 2 * info["couches"] * info["tetes_kv"] * info["dim_tete"] * 2 * a.num_ctx
    resume = {"modele": modele, "quantification": ql, "parametres": info["parametres"],
              "taille_fichier_go": (taille_fichier(modele) or 0) / GO,
              "memoire_calculee_naive_go": poids_naif / GO,
              "memoire_calculee_poids_go": poids_eff / GO, "kv_cache_calcule_go": kv / GO,
              "memoire_calculee_totale_go": (poids_eff + kv) / GO,
              "memoire_mesuree_go": (size or 0) / GO, "vram_mesuree_go": (vram or 0) / GO,
              "debit_tok_s_median": statistics.median(debits) if debits else None,
              "latence_med_s": statistics.median(lat), "latence_chargement_s": chargement,
              "pass_at_1": p1, "pass_at_5": None if p5 != p5 else p5, "nb_taches": len(par_tache), "essais_par_tache": a.essais,
              "temperature": a.temperature, "num_ctx": a.num_ctx}
    return resume, essais


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--modeles", nargs="+", default=["qwen3:1.7b-q4_K_M", "qwen3:1.7b-q8_0"])
    ap.add_argument("--temperature", type=float, default=0.4)
    ap.add_argument("--essais", type=int, default=5)
    ap.add_argument("--num-ctx", type=int, default=4096)
    ap.add_argument("--taches", default=str(L.RACINE / "data/taches.jsonl"))
    ap.add_argument("--min-taches", type=int, default=15)
    ap.add_argument("--delai-test", type=int, default=10)
    a = ap.parse_args()
    L.verifier_environnement()
    taches = L.charger_taches(a.taches, a.min_taches)
    sortie = L.RACINE / "resultats"
    sortie.mkdir(exist_ok=True)
    resumes, tous = [], []
    for m in a.modeles:
        r, e = mesurer(m, taches, a)
        resumes.append(r); tous += e
        L.decharger(m)
    with open(sortie / "quant.jsonl", "w", encoding="utf-8") as fh:
        for r in resumes:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    with open(sortie / "quant_essais.jsonl", "w", encoding="utf-8") as fh:
        for e in tous:
            fh.write(json.dumps(e, ensure_ascii=False) + "\n")
    print("\n| modèle | quant | fichier Go | calculée Go | mesurée Go | tok/s | latence s | pass@1 |\n|---|---|---|---|---|---|---|---|")
    for r in resumes:
        print(f"| {r['modele']} | {r['quantification']} | {r['taille_fichier_go']:.2f} | {r['memoire_calculee_totale_go']:.2f} | "
              f"{r['memoire_mesuree_go']:.2f} | {r['debit_tok_s_median'] or 0:.1f} | {r['latence_med_s']:.1f} | {r['pass_at_1']:.3f} |")


if __name__ == "__main__":
    main()
