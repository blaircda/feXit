# feXit 
feXit (pronounced "feck-it") is a LaTeX compiler with an AI agent inside
It can fix errors in a single file. 
The original version lives inside the pdf building pipeline of [snrXvAI](https://blaircda.github.io/snrXvAI/).
This version is a standalone. Work in progress.
## Usage

`fexit file.tex -m model_slug`

where `model_slug` is an OpenRouter model identifier, e.g. `nvidia/nemotron-3.5-super-vl:free` (the default) 

`fexit` attempts to compile `file.tex` using `latexmk`/ `pdflatex` 
If `file.pdf` is not produced, it runs a custom agent loop with calls to the specified model. The agent has access to 4 tools:

`read_log_file`: reads `file.log` 
`read_tex_file`: reads `file.tex`
`edit_tex_file`: edits `file.tex` by string replacement
`build_pdf`: attempts to compile the pdf. If unsuccessful, the error details from `file.log` are automatically passed back to the model

Future development: may add a `search_tex_file` 

The agent loop terminates after a specified number of iterations, or if the agent does not call a tool (this may need revision).

# Evaluations

A small experiment with 3 broken files (see `evals/files`) and various models gave the following data. All values are averages over 3 trials per file.

| Model                             | Success rate | Time (s) | Cost ($) | Input tokens | Output tokens | Model calls | Tool calls |
| :-------------------------------- | -----------: | -------: | -------: | -----------: | ------------: | ----------: | ---------: |
| mistralai/mistral-small-2603      |            1 |    13.87 |   0.0018 |        29798 |           633 |         9.6 |        8.9 |
| openai/gpt-6-luna                 |            1 |     16.6 |   0.0012 |        28540 |           629 |           7 |        7.3 |
| tencent/hy4-flash                 |            1 |    17.63 |   0.0007 |        28090 |           740 |         8.2 |        8.4 |
| z-ai/glm-5.3-flash                |            1 |    18.38 |   0.0051 |       106114 |          1345 |        10.4 |       10.1 |
| nvidia/nemotron-3.5-super-vl:free |            1 |     20.7 |        0 |        26039 |          1205 |         9.2 |        8.3 |
| openrouter/free                   |            1 |    92.97 |        0 |        86417 |          1739 |        12.1 |       12.3 |
| anthropic/claude-haiku-5.5        |         0.89 |    11.58 |   0.0025 |        19274 |          1219 |         5.7 |        7.6 |
| qwen/qwen4-35b-a3b                |         0.89 |    20.19 |   0.0017 |        50226 |          5323 |         8.8 |        8.6 |
| deepseek/deepseek-v4.1-flash      |         0.89 |    26.25 |   0.0025 |        62574 |          5392 |         8.4 |        8.6 |
| meta/muse-ember-1.1:free          |         0.44 |     9.91 |        0 |        44840 |          1282 |         6.4 |          7 |
| recursive/flint-v1.1:free         |         0.33 |   211.03 |        0 |       373584 |          4339 |        18.6 |       24.4 |

Failures: one Haiku trial stopped trying to fix the file because it did not want to comment out an `\input{appendix.tex}` command (to do: alter prompt to clarify what to do). One DeepSeek trial regurgitated (in Chinese) part of a scraped webpage hosting a document on functional equations and then looped endless variations based on this. The Muse Ember trials failed due to responding with text and not with tool calls - no other models had this problem. The Flint trials tended to time out. 

Limitations: I have not controlled for provider or reasoning effort.