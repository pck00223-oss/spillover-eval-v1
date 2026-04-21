import pandas as pd

df = pd.read_csv("data/tables/main_results.csv")

# 1) 目标区层面
target_summary = df["target_success"].value_counts(dropna=False).rename_axis("target_success").reset_index(name="count")
target_summary.to_csv("data/tables/summary_target.csv", index=False, encoding="utf-8-sig")

# 2) 空间分布层面
spatial_summary = df["spatial_distribution"].value_counts(dropna=False).rename_axis("spatial_distribution").reset_index(name="count")
spatial_summary.to_csv("data/tables/summary_spatial.csv", index=False, encoding="utf-8-sig")

# 3) 污染模式层面
pattern_summary = df["manual_spillover_pattern"].value_counts(dropna=False).rename_axis("manual_spillover_pattern").reset_index(name="count")
pattern_summary.to_csv("data/tables/summary_pattern.csv", index=False, encoding="utf-8-sig")

# 4) 按任务类型看 boundary / irrelevant
task_summary = df.groupby("edit_type")[["boundary_score", "irrelevant_score"]].agg(["mean", "median", "min", "max"])
task_summary.to_csv("data/tables/summary_task_scores.csv", encoding="utf-8-sig")

print("Saved:")
print("  data/tables/summary_target.csv")
print("  data/tables/summary_spatial.csv")
print("  data/tables/summary_pattern.csv")
print("  data/tables/summary_task_scores.csv")
