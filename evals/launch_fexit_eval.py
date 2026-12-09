"""
quick and dirty fexit eval script
"""
import itertools, shutil, subprocess, os, signal
from pathlib import Path
#from time import perf_counter
from config import MODELS, AGENTS, FILE_DIR, FILES, RUN_DIR

for file in FILES:
    print(f"\n{file}\n")
    for model, i in itertools.product(MODELS, range(1, AGENTS+1)):
        print(f"{model['name']} run {i}")
        file_path = FILE_DIR / file

        SANDBOX = Path.home() / "agent_sandbox"   
        active  = SANDBOX / "work"
        final  = RUN_DIR / f"{file_path.stem}" / f"{model['name']}_{i}"

        if active.exists() or final.exists():
            raise SystemExit("leftover folder: clean up first")

        active.mkdir(parents=True)
        final.mkdir(parents=True)

        shutil.copy(file_path, active)

        command = ["fexit", "-l", "-m", model['slug'], file]
        print(f"Running command: {' '.join([str(c) for c in command])}")

        proc = subprocess.Popen(command, cwd=active,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                text=True, start_new_session=True)
        try:
            stdout, stderr = proc.communicate(timeout=300)
        except subprocess.TimeoutExpired as e:
            print("Timeout!")
            try:
                os.killpg(proc.pid, signal.SIGKILL)   # kill anything running e.g. pdflatex, latexmks
            except ProcessLookupError:
                pass                                  # the group already ended by itself
            proc.communicate()                        # wait for it to end, close the pipes
        finally:
            active.rename(final)
            print(f"{final.name}: exit {proc.returncode}")

            log_file = final /  f"fexit_{file_path.stem}.jsonl"
            summary_file = "summary.csv"
            command = ["python3", "parse_log.py", log_file, "-x", "-s", summary_file]
            print(f"Running command: {' '.join([str(c) for c in command])}")
            
            proc = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            print(f"Log parsing ran with exit {proc.returncode}\n")
