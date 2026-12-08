"""Clean rerun of the sealed extension into results/rerun/ (same locked venv, bytecode and caches off)."""
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "scripts"))
import run_extension  # noqa: E402

if __name__ == "__main__":
    print(run_extension.run(out_dir=os.path.join(PKG, "results", "rerun")))
