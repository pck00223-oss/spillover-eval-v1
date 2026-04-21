import pandas as pd

path = "data/tables/annotations.csv"
df = pd.read_csv(path)

df.loc[df["sample_id"] == "case_003", "target_success"] = "partial"
df.loc[df["sample_id"] == "case_003", "spatial_distribution"] = "boundary_dominant"
df.loc[df["sample_id"] == "case_003", "manual_spillover_pattern"] = "boundary"
df.loc[df["sample_id"] == "case_003", "notes"] = "target object changed but geometry drift is large; spillover mainly near contour"

df.loc[df["sample_id"] == "case_005", "target_success"] = "partial"
df.loc[df["sample_id"] == "case_005", "spatial_distribution"] = "none"
df.loc[df["sample_id"] == "case_005", "manual_spillover_pattern"] = "none"
df.loc[df["sample_id"] == "case_005", "notes"] = "beverage change is subtle; no clear non-target spillover"

df.to_csv(path, index=False, encoding="utf-8-sig")
print(df)
