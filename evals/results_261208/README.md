### Setup

3 broken files:

| File               | Source                                                | Errors                                                                                        |
| ------------------ | ----------------------------------------------------- | --------------------------------------------------------------------------------------------- |
| `test.tex`         | Created by me                                         | \E used in equation instead of E                                                              |
| `generated.tex`    | Gemini via snrXvAI                                    | Missing tikz library. Incorrect environment \begin{1}                                         |
| `broken_paper.tex` | Paper written by me with deliberate errors introduced | Typo `\partial_\aalpha`. Input of non-existent file `appendix.tex`. Missing `amsymb` package. |

I trialled various inexpensive models, 3 trials per file above.
### Summary

Total feXit trials: 99

Total failures: 7

Total errors: 7

Success rate: 0.86

Total cost of trials: $0.14

Average cost per trial: $0.0014

Average time per trial: 41.74s

Average time per trial (excl. errors): 28.25s

### File breakdown

For successful trials:

| File             |        Mean edits |        Min edits |        Max edits |
| :--------------- | ----------------: | ---------------: | ---------------: |
| broken-paper.tex |               3.3 |                3 |                8 |
| generated.tex    |               3.1 |                2 |                5 |
| test.tex         |               1.2 |                1 |                3 |
| **File**         | **Mean time (s)** | **Min time (s)** | **Max time (s)** |
| broken-paper.tex |             34.13 |            12.94 |           168.86 |
| generated.tex    |             34.27 |            10.75 |           222.69 |
| test.tex         |             18.88 |             4.01 |              278 |
| **File**         | **Mean cost ($)** | **Min cost ($)** | **Max cost ($**) |
| broken-paper.tex |            0.0026 |                0 |           0.0248 |
| generated.tex    |             0.002 |                0 |           0.0064 |
| test.tex         |            0.0004 |                0 |           0.0012 |

### Model breakdown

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


![Cost and success](img/eval_cost_success.png)![Time and success](img/eval_time_success.png)
![Cost and time](img/eval_cost_time.png)