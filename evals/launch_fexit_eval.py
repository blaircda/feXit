"""
quick and dirty fexit eval script
"""
import itertools, shutil, subprocess
from pathlib import Path
#from time import perf_counter

MODELS = [
            {"slug": "openrouter/free:free", "name": "openrouter-free"},
            {"slug": "nvidia/nemotron-3.5-super-vl:free", "name": "nemotron-3-5-super-vl-free"},
            {"slug": "recursive/flint-v1.1:free", "name": "flint-v1-1-free"},
            {"slug": "baidu/ernie-5.5-flash-preview:free", "name": "ernie-5-5-flash-preview-free"},
            {"slug": "openai/gpt-6-luna", "name": "gpt-6-luna"},
            {"slug": "anthropic/claude-haiku-5.5", "name": "claude-haiku-5-5"},
            {"slug": "deepseek/deepseek-v4.1-flash", "name": "deepseek-v4-1-flash"},
            {"slug": "qwen/qwen4-35b-a3b", "name": "qwen4-35b-a3b"},
            {"slug": "tencent/hy4-flash", "name": "hy4-flash"},
            {"slug": "z-ai/glm-5.3-flash", "name": "glm-5-3-flash"},
            {"slug": "mistralai/mistral-small-2603", "name": "mistralai/mistral-small-2603"}
            #{"slug": "", "name": ""},
]

AGENTS = 1
FILE_DIR = Path("files")
FILES = ["test.tex"]


for file in FILES:
    print(f"{file}")
    for model, i in itertools.product(MODELS, range(1, AGENTS + 1)):
        print(f"{model} run {i} of {AGENTS}")
        file_path = FILE_DIR / file

        SANDBOX = Path.home() / "agent_sandbox"   
        active  = SANDBOX / "work"
        final  = Path("runs") / f"{file_path.stem}_{model['name']}_{i}"

        if active.exists() or final.exists():
            raise SystemExit("leftover folder: clean up first")

        active.mkdir(parents=True)
        final.mkdir(parents=True)

        shutil.copy(file_path, active)

        command = ["fexit", "-l", "-m", model['slug'], file]
        print(command)
        
        proc = subprocess.run(command, cwd=active, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        active.rename(final)
        print(f"{final.name}: exit {proc.returncode}")

        log_file = final /  f"fexit_{file_path.stem}.jsonl"
        summary_file = "summary.csv"
        command = ["python3", "parse_log.py", log_file, "-x", "-s", summary_file]
        
        proc = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        print(f"Log parsing ran with return code {proc.returncode}")
