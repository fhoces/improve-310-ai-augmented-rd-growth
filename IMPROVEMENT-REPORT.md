# Improvement report: Economic impacts of AI-augmented R&D

| | |
|---|---|
| Study | Economic impacts of AI-augmented R&D |
| Authors | Tamay Besiroglu, Nicholas Emery-Xu and Neil Thompson, 2024 |
| Version used | Research Policy 53 (2024) 105037, https://doi.org/10.1016/j.respol.2024.105037; the working paper, https://arxiv.org/abs/2212.08198, for the data appendix |
| Census score before | 3 of 6: code not published |
| Census score after | 4 of 6: the chain runs from public files and the main number misses |
| Date | 25 December 2026 |
| Done by | Claude Opus, under the census project's improvement protocol |
| Cost | 3.38 dollars at API list prices: 1.61 for the searches, the code and its checks and 1.77 for the second check and this repository |

## 1. Summary
The authors published their data without code. This work adds code that goes from the published data to the pooled computer vision estimate and to the growth number. It gives growth of 10.3 and 3.2 percent a year, against 2.1 and 2.4 percent in the paper, so the main number is not reproduced.

## 2. What the authors published
- A data archive of 8.7 GB at https://futuretech.mit.edu/datasets, described there as the data used in the paper. It holds five data files and no code.
- Two files list the computer vision models, 107 for image classification and 49 for object detection. Each row has the performance, the training compute and the human capital index.
- Two files list the baseline models that each publication names. The fifth file, of 38.7 GB, holds the training data of the neural network that makes the human capital index.
- On 25 December 2026 three searches of GitHub repositories, one request to the GitHub search service for the second author's name, a search of DataCite and the data page of the authors' laboratory showed no code.

## 3. What was improved
- The sample and the gain in performance of each model, built from the four small files (`code/run_all.py`).
- The six regressions of Tables 1 and 2, with their standard errors (same file).
- The growth formula, equation 4 of the paper, applied to our estimates. The paper does not print the population growth rate that it uses. We backed out 1.0 percent from the printed results of the four models that are not pooled (same file).
- Diagnostics that show how the result moves with the open choices (`out/diagnostics.tsv` and `out/diagnostics_after.tsv`).

## 4. How it was checked
The rule was written down before any regression was run (`log/frozen.txt`). Sample sizes under five readings of the baseline had been seen by then. No regression result had been seen. A second check on the same day, by a helper that had not built the code, corrected one choice of that rule (section 6, extra data). The table gives the numbers after the correction. Before it, growth was 5.32 (C1) and 2.71 (C2).

| Check | Ours | Paper | Result |
|---|---|---|---|
| Growth, model C1, percent a year | 10.32 | 2.1 | missed |
| Growth, model C2, percent a year | 3.16 | 2.4 | missed |
| C1, elasticity to capital (standard error) | 0.142 (0.024) | 0.145 (0.022) | within 4 percent |
| C1, elasticity to human capital | 0.135 (0.082) | 0.278 (0.088) | missed |
| C2, elasticity to capital | 0.188 (0.027) | 0.176 (0.017) | missed, 7 percent above |
| C2, elasticity to human capital | 0.265 (0.080) | 0.298 (0.076) | missed, 11 percent below |
| C2, trend | -0.138 (0.033) | 0.032 (0.004) | missed, opposite sign |
| Models, image classification | 97 | 96 | missed |
| Models, object detection | 43 | 40 | missed |
| Growth formula on the printed C1 and C2 | 2.09 and 2.41 | 2.1 and 2.4 | agrees |

- The estimates for the separate tasks (models A1 to B2) miss as well, except the human capital elasticity of A2. All pairs are in `out/checks.txt`. An entry `nan` there means that the growth formula has no steady state at that capital share.
- The growth formula is therefore not the cause of the miss. The cause lies in the regressions, that is in the sample or in the variables.
- The growth number reacts strongly to the capital share. Our share for C1 is 0.51 against 0.34 in the paper, and this turns 2.1 percent into 10.3 percent. The 90 percent bootstrap interval of our share is wide (0.31 to 1.03 for C1, 0.29 to 0.60 for C2) and holds the paper's share.
- None of the four other readings of the baseline gives both printed numbers. The nearest one, the median of the 12 months before each model, gives 2.6 and 2.2.
- Four tests that must miss the printed pair do miss it: today's capital share, the two elasticities exchanged, compute shuffled over the models, and a baseline read in the wrong direction. Because the main result also misses, these tests say little here.
- A second regression program gives the same coefficients for C1 and C2 on our sample.
- A separate script, written from the paper before our code was opened, builds the sample again and gives the same 15 estimates and standard errors (`test/independent.py`). It catches a planted error in the baseline and a planted loss of rows.
- The printed log likelihoods imply a residual spread of about 0.37 for model A2 and 0.71 for model B1. Ours are 0.46 and 0.54. This suggests that the measured gains themselves differ from those of the paper, not only the regression.

## 5. What it does not do
- It does not show that the paper's estimates are wrong. The paper leaves several steps open, and the authors' code could settle them.
- It does not rebuild the human capital index or the compute estimates. Both are taken from the authors' files.
- It does not rebuild the generalized least squares estimate of model A1. The paper does not state the form of the variance. Ordinary least squares stands in its place. In our sample the Breusch-Pagan test does not reject equal variances for A1 (p = 0.15), so the paper's own rule would select ordinary least squares there.
- It does not rebuild the bootstrap intervals of Figure 4 or the other window lengths of Tables 3 and 8.

## 6. Choices the paper does not state, or states in two ways
- **Baseline of a period.** We take the median over all baseline models named by publications of the same calendar year. The paper says "take the median of their performance" and does not name the set of publications.
- **Models that leave.** A model whose gain is not above zero has no logarithm and leaves the sample. This removes 9 image models and 5 object models. One more object model has a human capital index of zero, and one image model lacks the authors' mark for inclusion.
- **Sample size.** The files hold 107 and 49 models and the paper uses 96 and 40. No reading that we tried gives these two numbers.
- **Time term.** Table 6 of the paper shows a linear trend, and the text on page 7 speaks of year fixed effects. We follow the table. The printed log likelihoods agree with this: the second models fit better than the first, which could not happen if the first had year effects.
- **Extra data.** The object detection file has the value 0.5 for 41 models. The paper calls the variable binary (page 7), and the note of Table 6 gives 1 to a model with extra data, pre-training included. We set these models to 1. The first version of this work kept 0.5 and gave growth of 5.32 and 2.71. Both versions miss.
- **Population growth.** 1.0 percent, backed out as described in section 3.

All choices are in `out/choices.tsv`.

## 7. How to get the data
The archive is public at https://futuretech.mit.edu/R%26D+paper+data.zip, without sign-in. The copy used was downloaded on 20 November 2026. `code/get_inputs.py` copies the four small files out of it, and the large file is never unpacked. Checksums are in `inputs/SOURCES.tsv`. The authors' files are not distributed here.

## 8. How to run it
From the folder `improved/`. Python 3 with pandas, numpy and scipy. The second program in `test` also needs statsmodels.

```
python3 code/get_inputs.py <the archive> inputs
python3 code/run_all.py inputs
python3 code/diagnostics_after.py inputs
python3 test/second_engine.py inputs
python3 test/independent.py inputs
```

`inputs/paper_values.tsv` holds the printed values of the paper that the checks use.

## 9. Files
- `code/`: the calculation, the diagnostics and the copy of the inputs out of the archive.
- `inputs/`: the list of sources and the printed values of the paper.
- `out/`: estimates, sample counts, checks, choices and diagnostics.
- `log/`: the rule written before the first regression, and the sample sizes seen before it.
- `test/`: the second regression program and the separate script of the second check.
