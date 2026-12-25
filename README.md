# Improvement of "Economic impacts of AI-augmented R&D" (Besiroglu, Emery-Xu and Thompson)

Research Policy 53 (2024) 105037.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: Python code, written from the paper
by the census project, that goes from the authors' published data to the pooled computer vision estimates and the growth of US productivity.
The code runs, and its main number does not match the paper: 10.3 and 3.2 percent a year, against 2.1 and 2.4. The paper leaves several steps open,
so this does not show that the paper is wrong. Everything is in `improved/`. It holds none of the authors' files.

## Where to get the original materials

- **The paper**: https://doi.org/10.1016/j.respol.2024.105037 (open access). The working paper is at https://arxiv.org/abs/2212.08198.
- **The authors' data** (public, 8.7 GB): https://futuretech.mit.edu/R%26D+paper+data.zip, listed at https://futuretech.mit.edu/datasets. Only four
  small files in it are used. The authors published no code.

## Running

Python 3 with pandas, numpy and scipy (and statsmodels for one test). From `improved/`:

    python3 code/get_inputs.py <the archive> inputs    # copies the four small files
    python3 code/run_all.py inputs                     # estimates, growth, checks
    python3 code/diagnostics_after.py inputs           # diagnostics of the miss
    python3 test/second_engine.py inputs               # second regression program
    python3 test/independent.py inputs                 # separate script, compared with out/
