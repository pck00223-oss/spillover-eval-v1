import pandas as pd

def aggregate_results(results_df: pd.DataFrame):
    return results_df.describe(include="all")

def summarize_by_edit_type(results_df: pd.DataFrame):
    if "edit_type" not in results_df.columns:
        return pd.DataFrame()
    return results_df.groupby("edit_type").mean(numeric_only=True)

def summarize_by_pattern(results_df: pd.DataFrame):
    if "spillover_pattern" not in results_df.columns:
        return pd.DataFrame()
    return results_df["spillover_pattern"].value_counts().to_frame("count")
