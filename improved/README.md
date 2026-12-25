# AI-augmented R&D (Besiroglu, Emery-Xu and Thompson, 2024): code written from the paper

The report is in [../IMPROVEMENT-REPORT.md](../IMPROVEMENT-REPORT.md).

- `code/`: `get_inputs.py` copies four small files out of the authors' archive, `run_all.py` makes the estimates and the growth numbers, `diagnostics_after.py`
  makes the diagnostics chosen after the miss was seen.
- `inputs/`: `SOURCES.tsv` (addresses and checksums) and `paper_values.tsv` (printed numbers that the checks compare with). The authors' files go here.
- `out/`: the results. `checks.txt` lists every check, passed or failed. `choices.tsv` lists every choice.
- `log/`: the rule written before the first regression, with the dated correction of the second check.
- `test/`: two tests.
