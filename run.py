"""Run one notebook without Jupyter or Kaggle.

Example: python run.py notebooks/01_main_analysis.ipynb --input DATA_FOLDER --output OUT_FOLDER
"""
import argparse, json, os

import matplotlib
matplotlib.use("Agg")

p = argparse.ArgumentParser()
p.add_argument("notebook")
p.add_argument("--input", required=True, help="folder that holds the dataset files, in any subfolder")
p.add_argument("--output", required=True, help="folder for the aggregate tables")
p.add_argument("--quick", action="store_true", help="small sample and few repeats, for testing only")
a = p.parse_args()

os.environ.update(INPUT_DIR=a.input, OUTPUT_DIR=a.output)
if a.quick:
    os.environ["QUICK"] = "1"
space = {"__name__": "__main__"}
with open(a.notebook, encoding="utf-8") as f:
    cells = json.load(f)["cells"]
for i, c in enumerate(cells):
    if c["cell_type"] == "code":
        exec(compile("".join(c["source"]), f"cell_{i}", "exec"), space)
