"""Run every GPU benchmark and zip the results.

    python run_all.py

Installs everything into a .venv folder next to this file, downloads the two
code repositories into work/, runs them, and writes send-this-back.zip.
A failed step does not stop the others, and its error ends up in the zip.
"""
import argparse
import datetime
import os
import platform
import shutil
import subprocess
import sys
import venv
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = HERE / "work"
VENV = HERE / ".venv"
LOG = HERE / "log.txt"
ZIP = HERE / "send-this-back.zip"

REPOS = ["cuda-demapper", "scheduler-playground"]
PACKAGES = ["numpy<2.5","matplotlib", "pytest", "numba-cuda[cu12]", "cupy-cuda12x[ctk]"]

# (name, repo, command, result file it should produce)
STEPS = [
    ("Check the demapper gives correct answers", "cuda-demapper", ["-m", "pytest", "-q"], None),
    ("Time the demapper kernels", "cuda-demapper", ["benchmark_gpu.py"], "results/gpu_benchmark.md"),
    ("Time the plain CUDA C++ demapper", "cuda-demapper", ["benchmark_raw.py"], "results/raw_cuda_benchmark.md"),
    ("Time the scheduler on the CPU", "scheduler-playground", ["benchmark_speed.py"], "results/speed_cpu.md"),
    ("Time the scheduler on the GPU", "scheduler-playground", ["benchmark_speed.py", "--gpu"], "results/speed_gpu.md"),
]


def say(text):
    print(text, flush=True)
    with LOG.open("a", encoding="utf-8") as f:
        f.write(text + "\n")


def run(command, cwd=HERE):
    """Run a command, show its output live and copy it into the log."""
    say("$ " + " ".join(str(c) for c in command))
    env = {**os.environ, "PYTHONUNBUFFERED": "1", "PYTHONIOENCODING": "utf-8"}
    p = subprocess.Popen([str(c) for c in command], cwd=cwd, env=env, stdout=subprocess.PIPE,
                         stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
    for line in p.stdout:
        say(line.rstrip())
    return p.wait() == 0


def stop(message):
    say("\nSTOPPED: " + message)
    sys.exit(1)


def check_machine():
    if not (3, 10) <= sys.version_info[:2] <= (3, 13):
        stop(f"need Python 3.10 to 3.13, this is {platform.python_version()}. Install Python 3.12.")
    if shutil.which("git") is None:
        stop("Git is not installed. Get it from https://git-scm.com/downloads, then open a new terminal.")
    if shutil.which("nvidia-smi") is None:
        stop("no NVIDIA driver found (nvidia-smi is missing). Install the latest driver and restart.")
    if not run(["nvidia-smi", "--query-gpu=name,driver_version,memory.total", "--format=csv"]):
        stop("nvidia-smi is installed but failed. Update the NVIDIA driver and restart.")


def install():
    python = VENV / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    if not python.exists():
        say("Creating a private Python environment in .venv")
        venv.create(VENV, with_pip=True)
    say("Installing packages. This downloads a few GB the first time.")
    if not run([python, "-m", "pip", "install", "--upgrade", "pip"]) or \
            not run([python, "-m", "pip", "install", *PACKAGES]):
        stop("installing packages failed. Check the internet connection and run this again.")
    return python


def download():
    WORK.mkdir(exist_ok=True)
    for repo in REPOS:
        target = WORK / repo
        if target.exists():
            # Undo result files from an earlier run so the update cannot conflict.
            ok = run(["git", "-C", target, "checkout", "--", "."]) and \
                run(["git", "-C", target, "pull", "--ff-only"])
        else:
            ok = run(["git", "clone", f"https://github.com/Kaushik2210/{repo}.git", target])
        if not ok:
            stop(f"could not download {repo}.")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--no-install", action="store_true", help="use the current Python (for development)")
    ap.add_argument("--skip-gpu-check", action="store_true", help="run without a GPU (for development)")
    a = ap.parse_args()

    LOG.write_text("", encoding="utf-8")
    say(f"Started {datetime.datetime.now():%Y-%m-%d %H:%M}; {platform.platform()}; Python {platform.python_version()}")
    if not a.skip_gpu_check:
        check_machine()
    python = Path(sys.executable) if a.no_install else install()
    download()

    summary, produced = [], []
    for i, (name, repo, command, result) in enumerate(STEPS, 1):
        say(f"\n=== Step {i} of {len(STEPS)}: {name} ===")
        output = WORK / repo / result if result else None
        before = output.stat().st_mtime_ns if output and output.exists() else None
        ok = run([python, *command], cwd=WORK / repo)
        # A result file only counts if this run wrote it (the repos ship older ones).
        if ok and output and output.exists() and output.stat().st_mtime_ns != before:
            produced.append((output, f"{repo}/{output.name}"))
        summary.append(f"{'OK    ' if ok else 'FAILED'}  {name}")

    say("\n=== Summary ===")
    for line in summary:
        say(line)
    say(f"\nSend this file to your friend: {ZIP.name}")
    with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED) as z:
        z.write(LOG, "log.txt")
        for path, name in produced:
            z.write(path, name)


if __name__ == "__main__":
    main()
