import pandas as pd
from pathlib import Path

from config import TABLE_DIR
from src.analysis import summarize_by_edit_type, summarize_by_pattern

def main():
    results_path = TABLE_DIR / "results.csv"
    if not results_path.exists():
        print("results.csv not found")
        return

    df = pd.read_csv(results_path)
    print("=== Summary by edit_type ===")
    print(summarize_by_edit_type(df))
    print()
    print("=== Summary by pattern ===")
    print(summarize_by_pattern(df))

if __name__ == "__main__":
    main()
