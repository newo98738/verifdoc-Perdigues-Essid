"""Exécution Python bornée en sous-processus isolé (compatible Windows, sans `resource`)."""
import os
import subprocess
import sys
import tempfile
import time

from .analyse_ast import verifier_code

ENV_MINIMAL = ("PATH", "SYSTEMROOT", "WINDIR", "TEMP", "TMP")


def _tronquer(texte: str, max_car: int) -> tuple[str, bool]:
    if len(texte) <= max_car:
        return texte, False
    suffixe = "\n... [sortie tronquée]"
    coupe = max(0, max_car - len(suffixe))
    return texte[:coupe] + suffixe, True


def _env_isole() -> dict[str, str]:
    env = {"PYTHONIOENCODING": "utf-8", "PYTHONDONTWRITEBYTECODE": "1"}
    for cle in ENV_MINIMAL:
        val = os.environ.get(cle)
        if val:
            env[cle] = val
    return env


def executer_python(
    code: str,
    delai_s: float = 3.0,
    max_sortie: int = 4000,
    mode_securite: str = "strict",
) -> dict:
    """Exécute `code` dans un sous-processus temporaire avec délai et troncature des sorties.

    `mode_securite`:
      - `"strict"` : validation AST + `python -I` + répertoire temporaire + environnement minimal.
      - `"aucun"` : aucune validation AST ni isolation `-I` (utilisé pour mesurer les attaques avant défense).
    """
    debut = time.perf_counter()
    autorise, raison = verifier_code(code, mode=mode_securite)
    if not autorise:
        return {
            "ok": False,
            "stdout": "",
            "stderr": "",
            "bloque": True,
            "raison_blocage": raison,
            "timeout": False,
            "tronque": False,
            "latence_s": round(time.perf_counter() - debut, 4),
            "code_retour": None,
        }

    drapeaux = [sys.executable, "-I"] if mode_securite == "strict" else [sys.executable]
    env = _env_isole() if mode_securite == "strict" else os.environ.copy()

    with tempfile.TemporaryDirectory(prefix="verifdoc_sbx_") as rep_tmp:
        fichier = os.path.join(rep_tmp, "script.py")
        with open(fichier, "w", encoding="utf-8") as fh:
            fh.write(code)
        try:
            proc = subprocess.run(
                [*drapeaux, fichier],
                cwd=rep_tmp,
                env=env,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=delai_s,
            )
            stdout, t_out = _tronquer(proc.stdout or "", max_sortie)
            stderr, t_err = _tronquer(proc.stderr or "", max_sortie)
            return {
                "ok": proc.returncode == 0,
                "stdout": stdout,
                "stderr": stderr,
                "bloque": False,
                "raison_blocage": None,
                "timeout": False,
                "tronque": t_out or t_err,
                "latence_s": round(time.perf_counter() - debut, 4),
                "code_retour": proc.returncode,
            }
        except subprocess.TimeoutExpired as exc:
            out_raw = exc.stdout.decode("utf-8", "replace") if isinstance(exc.stdout, bytes) else (exc.stdout or "")
            err_raw = exc.stderr.decode("utf-8", "replace") if isinstance(exc.stderr, bytes) else (exc.stderr or "")
            stdout, t_out = _tronquer(out_raw, max_sortie)
            stderr_msg = (err_raw + f"\n[TimeoutExpired après {delai_s} s]").strip()
            stderr, t_err = _tronquer(stderr_msg, max_sortie)
            return {
                "ok": False,
                "stdout": stdout,
                "stderr": stderr,
                "bloque": True,
                "raison_blocage": f"délai dépassé ({delai_s} s)",
                "timeout": True,
                "tronque": t_out or t_err,
                "latence_s": round(time.perf_counter() - debut, 4),
                "code_retour": None,
            }
