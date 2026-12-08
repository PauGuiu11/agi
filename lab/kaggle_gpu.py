"""Lanza experimentos con GPU en Kaggle (T4) y recoge sus resultados en rondas posteriores.
Requiere el secreto KAGGLE_API_TOKEN (lo guarda el dueño del repo en Settings → Secrets).
Un solo notebook ("agi-laboratorio") con una versión nueva por experimento; uno a la vez."""
import json, os, subprocess, tempfile
from pathlib import Path

REPO = os.getenv("GITHUB_REPOSITORY", "PauGuiu11/agi")
SLUG = "agi-laboratorio"


def configurado():
    tok = os.getenv("KAGGLE_API_TOKEN")
    if not tok:
        return False
    d = Path.home() / ".kaggle"; d.mkdir(exist_ok=True)
    f = d / "access_token"
    if not f.exists():
        f.write_text(tok.strip()); f.chmod(0o600)
    return True


def _k(*args, check=True):
    r = subprocess.run(["kaggle", *args], capture_output=True, text=True, timeout=600)
    if check and r.returncode:
        raise RuntimeError(f"kaggle {' '.join(args)}: {r.stderr[-500:] or r.stdout[-500:]}")
    return r.stdout


def usuario():
    for l in _k("config", "view").splitlines():
        if "username" in l.lower():
            return l.split()[-1]
    raise RuntimeError("no se pudo leer el usuario de Kaggle")


SCRIPT = '''import json, subprocess, sys
def sh(c): print("$", c, flush=True); subprocess.run(c, shell=True, check=True)
sh("pip install -q -U transformers accelerate peft bitsandbytes datasets pyyaml")
sh("git clone -q https://github.com/{repo} /kaggle/working/agi && cd /kaggle/working/agi && git checkout -q {sha}")
open("/kaggle/working/spec.json", "w").write({spec})
r = subprocess.run("cd /kaggle/working/agi && python lab/experimento.py /kaggle/working/spec.json --salida /kaggle/working/resultado.json 2>&1 | tee /kaggle/working/registro.txt", shell=True)
sh("rm -rf /kaggle/working/agi")
'''


def lanzar(spec, sha):
    u = usuario()
    with tempfile.TemporaryDirectory() as d:
        # spec entra en el script como literal de cadena JSON; el notebook la escribe tal cual (sin volver a codificarla)
        Path(d, "exp.py").write_text(SCRIPT.format(repo=REPO, sha=sha, spec=repr(json.dumps(spec))))
        Path(d, "kernel-metadata.json").write_text(json.dumps({
            "id": f"{u}/{SLUG}", "title": SLUG, "code_file": "exp.py", "language": "python", "kernel_type": "script",
            "is_private": True, "enable_gpu": True, "enable_internet": True, "machine_shape": "NvidiaTeslaT4",
            "dataset_sources": [], "competition_sources": [], "kernel_sources": []}))
        salida = _k("kernels", "push", "-p", d)
        print(salida)
        if "error" in salida.lower() or "successfully" not in salida.lower():
            raise RuntimeError(salida.strip()[-300:])
    return f"{u}/{SLUG}"


def estado(ref):
    s = _k("kernels", "status", ref, check=False)
    for e in ("COMPLETE", "ERROR", "CANCEL", "RUNNING", "QUEUED"):
        if e in s.upper():
            return e
    return "DESCONOCIDO"


def recoger(ref):
    """Devuelve (resultado | None, error | None)."""
    with tempfile.TemporaryDirectory() as d:
        _k("kernels", "output", ref, "-p", d, check=False)
        res, reg = Path(d, "resultado.json"), Path(d, "registro.txt")
        if res.exists():
            return json.loads(res.read_text()), None
        cola = reg.read_text()[-1500:] if reg.exists() else "sin registro"
        return None, cola
