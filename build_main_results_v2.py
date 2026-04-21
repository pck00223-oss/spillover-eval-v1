import pandas as pd

results = pd.read_csv("data/tables/results_v2.csv")
ann = pd.read_csv("data/tables/annotations.csv")
registry = pd.read_csv("data/tables/case_registry.csv")

df = results.merge(ann, on="sample_id", how="left")
df = df.merge(registry, on=["sample_id", "edit_type"], how="left")

df.to_csv("data/tables/main_results_v2.csv", index=False, encoding="utf-8-sig")

print(df[[
    "sample_id",
    "edit_type",
    "target_success",
    "spatial_distribution",
    "manual_spillover_pattern",
    "boundary_score",
    "irrelevant_score",
    "near_irrelevant_mse",
    "mid_irrelevant_mse",
    "far_irrelevant_mse"
]])
print("\nSaved: data/tables/main_results_v2.csv")
