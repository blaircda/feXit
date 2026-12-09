# feXit 
feXit (pronounced "feck-it") is a LaTeX compiler with an AI agent inside.
It can fix errors in a single file. 
The original version lives inside the pdf building pipeline of [snrXvAI](https://blaircda.github.io/snrXvAI/).
This version is a standalone. Work in progress. 
# Usage

Development installation via 

`pipx install --editable .`

works with a `.env` with an OpenRouter API key set. Then,

`fexit file.tex -m model_slug`

where `model_slug` is an (optional) OpenRouter model identifier, e.g. `nvidia/nemotron-3.5-super-vl:free` (the default). 

`fexit` attempts to compile `file.tex` using `latexmk`/ `pdflatex` 
If `file.pdf` is not produced, it runs a custom agent loop with calls to the specified model. The agent has access to 4 tools:

- `read_log_file`: reads `file.log` 
- `read_tex_file`: reads `file.tex`
- `edit_tex_file`: edits `file.tex` by string replacement
- `build_pdf`: attempts to compile the pdf. If unsuccessful, the error details from `file.log` are automatically passed back to the model

Future development: may add a `search_tex_file` 

The agent loop terminates after a specified number of iterations, or if the agent does not call a tool. 

Logs are saved to `$HOME/.feXit/logs` by default or alongside the `.tex` file in question if run with a flag `-l`.

# Evaluations

 Snapshots of my development evaluations can be viewed in the [evals directory](evals), focusing on the choice of model to use in the agent and time/cost performance. Ideally you want to choose something cheap (if not free) and efficient (hence quick).

My rough estimation of the amount of time it takes me to chase down and fix a single minor .tex error and recompile would be of the order of 1-5s. 

## Evaluation 1: 3 files

[evals/results_261208](evals/results_261208) for more details

A small experiment with 3 broken files requiring respectively 1, 2 and 3 fixes of varying complexity. I trialled various inexpensive models with 3 trials per file. Averaging the results lets you compare cost and time with success rate:

![Cost and success](evals/results_261208/img/eval_cost_success.png)
![Time and success](evals/results_261208/img/eval_time_success.png)

## Evaluation 2: a small LaTeX error test suite

[evals/results_261209](evals/results_261209) for more details

A more systematic experiment: 9 files with a single common LaTeX error and 1 file combining all 9. I dropped the less reliable models from the first evaluation, tweaked the system prompt and the reporting from the file reading functions to give the models more reliable data. Only 2 failures from 100 total trials, and a somewhat useful time vs cost picture:

![Time and cost comparison](evals/results_261209/img/eval_time_cost.png)
