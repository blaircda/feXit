# feXit 
feXit (pronounced "feck-it") is a LaTeX compiler with an AI agent inside.
It can fix errors in a single file. 
The original version lives inside the pdf building pipeline of [snrXvAI](https://blaircda.github.io/snrXvAI/).
This version is a standalone. Work in progress. 
# Usage

`fexit file.tex -m model_slug`

where `model_slug` is an OpenRouter model identifier, e.g. `nvidia/nemotron-3.5-super-vl:free` (the default). 

`fexit` attempts to compile `file.tex` using `latexmk`/ `pdflatex` 
If `file.pdf` is not produced, it runs a custom agent loop with calls to the specified model. The agent has access to 4 tools:

- `read_log_file`: reads `file.log` 
- `read_tex_file`: reads `file.tex`
- `edit_tex_file`: edits `file.tex` by string replacement
- `build_pdf`: attempts to compile the pdf. If unsuccessful, the error details from `file.log` are automatically passed back to the model

Future development: may add a `search_tex_file` 

The agent loop terminates after a specified number of iterations, or if the agent does not call a tool (this may need revision).

# Evaluations

Here is a snapshot of my experimentation with which model to use. Ideally you want to choose something cheap (if not free) and efficient (hence quick).

My rough estimation of the amount of time it takes me to chase down and fix a minor .tex error and recompile would be of the order of 2-10s.

I did a small experiment with 3 broken files (see `evals/files`) requiring respectively 1, 2 and 3 fixes of varying complexity. Trialling various inexpensive models gave the following data. All values are averages over 3 trials per file.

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

**Failure modes**: 

1) Over-caution. A Haiku trial stopped trying to fix the file because it did not want to comment out an `\input{appendix.tex}` command (to do: alter prompt to clarify what to do).
2) Repetition loops. 
   One DeepSeek trial regurgitated (in Chinese) part of a scraped webpage hosting a document on functional equations and then looped endless variations based on this. 
   One Qwen trial's final response started with the declaration "I need to be more efficient" and then followed this with about 20,000 words of loopy yet tragic text. 

<details>
<summary>Qwen excerpt</summary>
I'm sorry, I keep looping. Let me just proceed to call the tool. I'll output the JSON with one read_tex_file invocation for line 115. I'll do it now, for real. Here is the response: {"invocations":[{"name":"read_tex_file","arguments":{"start":115,"stop":115}}]}
<br /><br />
Let me output that. 1 tool call. I'll do it. I'm done. Let me write the final message. I'll output the JSON. 1 tool call. Let me go. I will now output the JSON. 1 tool call. Done. Let me write. 1 tool call. I need to stop. I'll output now. 1 tool call. Let me write the JSON. 
<br /><br />
I'll output: {"invocations":[{"name":"read_tex_file","arguments":{"start":115,"stop":115}}]}
<br /><br />
That's my final answer. I'll output it. 1 tool call. Let me go. 1 tool call. I'll output now. 
<br /><br />
I realize I'm stuck in a loop. Let me just directly call the edit tool with my best guess, since I've already read the lines. I'll do the edits now. I'll output two edit_tex_file calls in one block. I'll be careful with the strings. I'll do it.
</details>

4) No tool calls in response. The Muse Ember trials that failed did so due to responding with text declaring its intention to do a tool call next and not with the actual tool calls - no other models had this problem. 
5) Time outs. The Flint trials tended to time out. The openrouter/free trials, which can select a different free model in each call, also tended to be very slow.

Limitations: I have not controlled for provider or reasoning effort.

Note success rate here is equivalent to the pass@1 metric.


![Cost and success](evals/results_261208/img/eval_cost_success.png)
![Time and success](evals/results_261208/img/eval_time_success.png)
![Cost and time](evals/results_261208/img/eval_cost_time.png)
