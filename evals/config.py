from pathlib import Path

MODELS = [
            {"slug": "openrouter/free", "name": "openrouter-free"},
            {"slug": "nvidia/nemotron-3.5-super-vl:free", "name": "nemotron-3-5-super-vl-free"},
            {"slug": "nvidia/nemotron-3.5-super-vl:nitro", "name": "nemotron-3-5-super-vl-nitro"},
            {"slug": "openai/gpt-6-luna", "name": "gpt-6-luna"},
            {"slug": "anthropic/claude-haiku-5.5", "name": "claude-haiku-5-5"},
            {"slug": "deepseek/deepseek-v4.1-flash", "name": "deepseek-v4-1-flash"},
            {"slug": "qwen/qwen4-35b-a3b", "name": "qwen4-35b-a3b"},
            {"slug": "tencent/hy4-flash", "name": "hy4-flash"},
            {"slug": "z-ai/glm-5.3-flash", "name": "glm-5-3-flash"},
            {"slug": "mistralai/mistral-small-2603", "name": "mistral-small-2603"},
            #{"slug": "", "name": ""},
]

AGENTS = 1
FILE_DIR = Path("files")
RUN_DIR = Path("results_261209/runs")
FILES = [ f"file{n}.tex" for n in range(1,11)]
