from pathlib import Path

MODELS = [
            {"slug": "openrouter/free", "name": "openrouter-free"},
            {"slug": "nvidia/nemotron-3.5-super-vl:free", "name": "nemotron-3-5-super-vl-free"},
            {"slug": "recursive/flint-v1.1:free", "name": "flint-v1-1-free"},
            {"slug": "openai/gpt-6-luna", "name": "gpt-6-luna"},
            {"slug": "anthropic/claude-haiku-5.5", "name": "claude-haiku-5-5"},
            {"slug": "deepseek/deepseek-v4.1-flash", "name": "deepseek-v4-1-flash"},
            {"slug": "qwen/qwen4-35b-a3b", "name": "qwen4-35b-a3b"},
            {"slug": "tencent/hy4-flash", "name": "hy4-flash"},
            {"slug": "z-ai/glm-5.3-flash", "name": "glm-5-3-flash"},
            {"slug": "mistralai/mistral-small-2603", "name": "mistral-small-2603"},
            {"slug": "meta/muse-ember-1.1:free", "name": "muse-ember-1-1-free"}
            #{"slug": "", "name": ""},
]

AGENTS = 3
FILE_DIR = Path("files")
RUN_DIR = path("runs")
FILES = ["test.tex", "generated.tex", "broken-paper.tex"]
