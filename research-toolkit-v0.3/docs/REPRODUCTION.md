# Independent reproduction checklist
- Record repository commit, Python and dependency versions; preserve source dataset hashes.
- Verify original CSVs using v0.2 verify_release.py; do not regenerate existing released data and overwrite its hashes.
- Run the 28+ test suite; capture stdout, environment and exit status.
- Run run_experiments.py. Compare generated outputs with committed results at recorded precision. Report differences; exact floating-point reproducibility may depend on platform.
- Execute all notebook cells: build_notebooks.py --execute uses ordinary Python, or run in Jupyter from the notebooks folder.
- Identify one methodological limitation, a baseline stronger than the proposed method, and one additional unseen condition.
- For an independent assessment, do not use author-provided answer templates as conclusions. Report actual review or reproduction with date, version, context, critique and any relationship. Contact the owner only with genuinely performed results.
- Do not submit private, proprietary, customer, student or evaluator-identifying data through public issues. Inform owner of licensing restrictions.
