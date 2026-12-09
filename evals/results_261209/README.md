# LaTeX Error test suite

Test LaTeX files in [files]

| **File** | **Error**                                                        |
| -------- | ---------------------------------------------------------------- |
| file1    | Undefined control sequence (\alphaa)                             |
| file2    | Undefined control sequence (missing amsmath)                     |
| file3    | Missing $ inserted (math content used outside math mode)         |
| file4    | Runaway argument (\textbf{ with no close)                        |
| file5    | Mismatched environment (\begin{itemize} ended by \end{document}) |
| file6    | File not found (\input{appendix.tex})                            |
| file7    | File not found (\usepackage{nicepackage})                        |
| file8    | Missing tikz library                                             |
| file9    | Misplaced alignment tab character & in a table environment       |
| file10   | All of the above                                                 |

## Summary

Models tested: 10, once on each file

Total feXit trials: 100

Total failures: 1

Total errors: 1

Success rate: 0.98

Total cost of trials: $0.20

Average cost per trial: $0.0020

Average time per trial: 14.46s

Average time per trial (successful only): 12.18s

## File breakdown

For successful runs:

| File       |    Mean edits |    Min edits |    Max edits |
| :--------- | ------------: | -----------: | -----------: |
| file1.tex  |             1 |            1 |            1 |
| file2.tex  |           1.2 |            1 |            3 |
| file3.tex  |             1 |            1 |            1 |
| file4.tex  |           1.2 |            1 |            3 |
| file5.tex  |           1.3 |            1 |            4 |
| file6.tex  |           1.1 |            1 |            2 |
| file7.tex  |             1 |            1 |            1 |
| file8.tex  |             1 |            1 |            1 |
| file9.tex  |             1 |            1 |            1 |
| file10.tex |           9.9 |            9 |           16 |
| **File**   | **Mean time** | **Min time** | **Max time** |
| file1.tex  |          9.31 |          4.7 |        24.07 |
| file2.tex  |          9.27 |         4.71 |        20.26 |
| file3.tex  |          8.13 |         5.42 |        16.47 |
| file4.tex  |         11.55 |         6.03 |        23.49 |
| file5.tex  |          9.44 |         5.32 |         24.5 |
| file6.tex  |           7.9 |          4.4 |        25.37 |
| file7.tex  |          9.26 |         4.67 |        20.64 |
| file8.tex  |         10.59 |         5.62 |        28.65 |
| file9.tex  |          8.98 |         5.12 |        13.39 |
| file10.tex |         43.68 |        27.89 |         74.4 |
| **File**   | **Mean cost** | **Min cost** | **Max cost** |
| file1.tex  |        0.0005 |            0 |       0.0009 |
| file2.tex  |        0.0009 |            0 |       0.0031 |
| file3.tex  |        0.0005 |            0 |        0.001 |
| file4.tex  |         0.001 |            0 |       0.0019 |
| file5.tex  |        0.0007 |            0 |       0.0017 |
| file6.tex  |        0.0004 |            0 |       0.0007 |
| file7.tex  |        0.0005 |            0 |       0.0011 |
| file8.tex  |        0.0009 |            0 |       0.0019 |
| file9.tex  |        0.0007 |            0 |       0.0016 |
| file10.tex |        0.0039 |            0 |       0.0092 |

## Model breakdown

Averaged across all 10 files, sorted by success rate (descending) and then time (ascending)

| Model                              |   Success rate |   Time |   Cost |   Input tokens |   Output tokens |   Model calls |   Tool calls |
|:-----------------------------------|---------------:|-------:|-------:|---------------:|----------------:|--------------:|-------------:|
| anthropic/claude-haiku-5.5         |            1   |   8.45 | 0.0019 |          15258 |             790 |           4.2 |          5.8 |
| deepseek/deepseek-v4.1-flash       |            1   |   9.31 | 0.0011 |          17969 |             685 |           6.2 |          5.9 |
| qwen/qwen4-35b-a3b                 |            1   |   9.45 | 0.0007 |          17603 |             485 |           6.2 |          5.9 |
| openai/gpt-6-luna                  |            1   |  11.16 | 0.0009 |          24999 |             343 |           7   |          6.3 |
| tencent/hy4-flash                  |            1   |  12.15 | 0.0005 |          22851 |             695 |           6.3 |          6.2 |
| mistralai/mistral-small-2603       |            1   |  13.05 | 0.0016 |          33666 |             471 |           9.9 |          8.9 |
| z-ai/glm-5.3-flash                 |            1   |  13.93 | 0.0016 |          18442 |             750 |           6.2 |          5.8 |
| nvidia/nemotron-3.5-super-vl:free  |            1   |  18.26 | 0      |          18929 |             781 |           6.9 |          6.1 |
| nvidia/nemotron-3.5-super-vl:nitro |            0.9 |  14.32 | 0.0121 |         146108 |            1574 |          14.1 |         13.3 |
| openrouter/free                    |            0.9 |  34.51 | 0      |          24533 |            1192 |           5.8 |          5.8 |

**Average time and cost comparison for all models**
![Cost vs time](img/eval_time_cost.png)

**Average time vs cost and Pareto frontier for models excluding the outliers (openrouter/free, nemotron:nitro) for a clearer picture**

![Pareto time against cost](img/eval_pareto_zoom.png)


