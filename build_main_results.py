import pandas as pd

results = pd.read_csv("data/tables/results.csv")
maskq = pd.read_csv("data/tables/mask_quality.csv")
ann = pd.read_csv("data/tables/annotations.csv")

main_ids = maskq.loc[maskq["keep_for_main"] == "yes", "sample_id"].tolist()
main_results = results[results["sample_id"].isin(main_ids)].copy()
main_results = main_results.merge(ann, on="sample_id", how="left")

main_results.to_csv("data/tables/main_results.csv", index=False, encoding="utf-8-sig")

print(main_results[[
    "sample_id",
    "edit_type",
    "boundary_score",
    "irrelevant_score",
    "target_success",
    "spatial_distribution",
    "manual_spillover_pattern"
]])
print("\nSaved: data/tables/main_results.csv")
