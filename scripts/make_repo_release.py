"""Susun repo_release/ (struktur repositori publik) dari artefak Fase A.

Tidak menyalin berkas yang belum ada: setiap bagian melaporkan apa yang hilang,
supaya paket rilis jujur terhadap data yang benar-benar terkumpul.
"""
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
REV = ROOT / "revisi_simulasi"
REL = ROOT / "repo_release"


def copy(src: Path, dst_dir: Path, label):
    dst_dir.mkdir(parents=True, exist_ok=True)
    if not src.exists():
        print(f"  [lewat] {label}: {src.name} belum ada")
        return False
    shutil.copy2(src, dst_dir / src.name)
    return True


def main():
    for sub in ("pkt", "scripts", "data", "logs", "figures"):
        (REL / sub).mkdir(parents=True, exist_ok=True)

    n = 0
    for p in sorted((REV / "pkt").glob("*.pkt")):
        n += copy(p, REL / "pkt", "pkt")
    for p in sorted((ROOT / "simulation").glob("*.pkt")):
        # versi default timer (4-16R) ikut dirilis
        shutil.copy2(p, REL / "pkt" / p.name)
        n += 1
    for p in sorted((REV / "scripts").glob("*.py")) + sorted((REV / "scripts").glob("*.js")):
        if p.name.startswith("_"):
            continue
        n += copy(p, REL / "scripts", "scripts")
    for p in sorted((REV / "data").glob("*")):
        if p.is_file():
            n += copy(p, REL / "data", "data")
    for p in sorted((REV / "logs").glob("*")):
        if p.is_file():
            n += copy(p, REL / "logs", "logs")
    for p in sorted((REV / "figures").glob("*.png")):
        n += copy(p, REL / "figures", "figures")
    print(f"{n} berkas disalin ke {REL}")

    git_dir = REL / ".git"
    if not git_dir.exists():
        subprocess.run(["git", "init", "-b", "main"], cwd=REL, check=False)
    subprocess.run(["git", "add", "-A"], cwd=REL, check=False)
    st = subprocess.run(["git", "status", "--porcelain"], cwd=REL, capture_output=True, text=True)
    print("git status:", (st.stdout or "").strip().splitlines()[:8])
    subprocess.run(["git", "-c", "user.name=OpenCode Fase A",
                    "-c", "user.email=fase-a@local",
                    "commit", "-m",
                    "Fase A: dataset revisi (matched timer, debug log msec, packet loss "
                    "resolusi tinggi, ekstensi skala) + skrip analisis"], cwd=REL, check=False)
    log = subprocess.run(["git", "log", "--oneline", "-3"], cwd=REL, capture_output=True, text=True)
    print(log.stdout.strip())


if __name__ == "__main__":
    main()
