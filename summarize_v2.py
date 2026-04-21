import pandas as pd
import numpy as np

MIN_PIXELS = 200
EPS = 1e-8

df = pd.read_csv("data/tables/main_results_v2.csv")

# 1. 目标区汇总
target_summary = (
    df["target_success"]
    .value_counts(dropna=False)
    .rename_axis("target_success")
    .reset_index(name="count")
)
target_summary.to_csv("data/tables/summary_target_v2.csv", index=False, encoding="utf-8-sig")

# 2. 空间分布汇总
spatial_summary = (
    df["spatial_distribution"]
    .value_counts(dropna=False)
    .rename_axis("spatial_distribution")
    .reset_index(name="count")
)
spatial_summary.to_csv("data/tables/summary_spatial_v2.csv", index=False, encoding="utf-8-sig")

# 3. 污染模式汇总
pattern_summary = (
    df["manual_spillover_pattern"]
    .value_counts(dropna=False)
    .rename_axis("manual_spillover_pattern")
    .reset_index(name="count")
)
pattern_summary.to_csv("data/tables/summary_pattern_v2.csv", index=False, encoding="utf-8-sig")

# 4. 按任务类型汇总分数
task_cols = [
    "boundary_score",
    "irrelevant_score",

    "near_irrelevant_mse",
    "mid_irrelevant_mse",
    "far_irrelevant_mse",

    "near_irrelevant_mad",
    "mid_irrelevant_mad",
    "far_irrelevant_mad",

    "near_irrelevant_ssim",
    "mid_irrelevant_ssim",
    "far_irrelevant_ssim",

    "near_irrelevant_pixels",
    "mid_irrelevant_pixels",
    "far_irrelevant_pixels",
]

task_summary = df.groupby("edit_type")[task_cols].agg(["mean", "median", "min", "max"])
task_summary.to_csv("data/tables/summary_task_scores_v2.csv", encoding="utf-8-sig")

# 5. 距离衰减分析
decay_df = df[[
    "sample_id",
    "edit_type",

    "near_irrelevant_mse",
    "mid_irrelevant_mse",
    "far_irrelevant_mse",

    "near_irrelevant_mad",
    "mid_irrelevant_mad",
    "far_irrelevant_mad",

    "near_irrelevant_ssim",
    "mid_irrelevant_ssim",
    "far_irrelevant_ssim",

    "near_irrelevant_pixels",
    "mid_irrelevant_pixels",
    "far_irrelevant_pixels",
]].copy()

# bucket 有效性过滤
decay_df["distance_eval_valid"] = (
    (decay_df["near_irrelevant_pixels"] >= MIN_PIXELS) &
    (decay_df["mid_irrelevant_pixels"] >= MIN_PIXELS) &
    (decay_df["far_irrelevant_pixels"] >= MIN_PIXELS)
)

def decay_ok_mse(row):
    if not row["distance_eval_valid"]:
        return np.nan
    a, b, c = row["near_irrelevant_mse"], row["mid_irrelevant_mse"], row["far_irrelevant_mse"]
    if pd.isna(a) or pd.isna(b) or pd.isna(c):
        return np.nan
    return a >= b >= c

def decay_ok_mad(row):
    if not row["distance_eval_valid"]:
        return np.nan
    a, b, c = row["near_irrelevant_mad"], row["mid_irrelevant_mad"], row["far_irrelevant_mad"]
    if pd.isna(a) or pd.isna(b) or pd.isna(c):
        return np.nan
    return a >= b >= c

def decay_ok_ssim(row):
    if not row["distance_eval_valid"]:
        return np.nan
    a, b, c = row["near_irrelevant_ssim"], row["mid_irrelevant_ssim"], row["far_irrelevant_ssim"]
    if pd.isna(a) or pd.isna(b) or pd.isna(c):
        return np.nan
    return a <= b <= c

decay_df["mse_decay_ok"] = decay_df.apply(decay_ok_mse, axis=1)
decay_df["mad_decay_ok"] = decay_df.apply(decay_ok_mad, axis=1)
decay_df["ssim_decay_ok"] = decay_df.apply(decay_ok_ssim, axis=1)

# ratio 指标
decay_df["mse_near_mid_ratio"] = decay_df["near_irrelevant_mse"] / (decay_df["mid_irrelevant_mse"] + EPS)
decay_df["mse_near_far_ratio"] = decay_df["near_irrelevant_mse"] / (decay_df["far_irrelevant_mse"] + EPS)

decay_df["mad_near_mid_ratio"] = decay_df["near_irrelevant_mad"] / (decay_df["mid_irrelevant_mad"] + EPS)
decay_df["mad_near_far_ratio"] = decay_df["near_irrelevant_mad"] / (decay_df["far_irrelevant_mad"] + EPS)

# 注意：把所有列补齐后再保存
decay_df.to_csv("data/tables/summary_distance_decay_v2.csv", index=False, encoding="utf-8-sig")

# overview：只把 MSE / MAD 当主证据，SSIM 降级
overview = pd.DataFrame([
    {
        "metric": "mse_decay_ok",
        "true_count": int(decay_df["mse_decay_ok"].fillna(False).sum()),
        "total": int(decay_df["mse_decay_ok"].notna().sum()),
        "ratio": float(decay_df["mse_decay_ok"].fillna(False).sum() / max(decay_df["mse_decay_ok"].notna().sum(), 1)),
        "use_as_main_evidence": "yes"
    },
    {
        "metric": "mad_decay_ok",
        "true_count": int(decay_df["mad_decay_ok"].fillna(False).sum()),
        "total": int(decay_df["mad_decay_ok"].notna().sum()),
        "ratio": float(decay_df["mad_decay_ok"].fillna(False).sum() / max(decay_df["mad_decay_ok"].notna().sum(), 1)),
        "use_as_main_evidence": "yes"
    },
    {
        "metric": "ssim_decay_ok",
        "true_count": int(decay_df["ssim_decay_ok"].fillna(False).sum()),
        "total": int(decay_df["ssim_decay_ok"].notna().sum()),
        "ratio": float(decay_df["ssim_decay_ok"].fillna(False).sum() / max(decay_df["ssim_decay_ok"].notna().sum(), 1)),
        "use_as_main_evidence": "no"
    },
])

overview.to_csv("data/tables/summary_distance_decay_overview_v2.csv", index=False, encoding="utf-8-sig")

ratio_overview = pd.DataFrame([
    {
        "metric": "mse_near_mid_ratio_mean",
        "value": float(decay_df.loc[decay_df["distance_eval_valid"], "mse_near_mid_ratio"].mean())
    },
    {
        "metric": "mse_near_far_ratio_mean",
        "value": float(decay_df.loc[decay_df["distance_eval_valid"], "mse_near_far_ratio"].mean())
    },
    {
        "metric": "mad_near_mid_ratio_mean",
        "value": float(decay_df.loc[decay_df["distance_eval_valid"], "mad_near_mid_ratio"].mean())
    },
    {
        "metric": "mad_near_far_ratio_mean",
        "value": float(decay_df.loc[decay_df["distance_eval_valid"], "mad_near_far_ratio"].mean())
    },
])

ratio_overview.to_csv("data/tables/summary_distance_ratio_overview_v2.csv", index=False, encoding="utf-8-sig")

print("Saved:")
print("  data/tables/summary_target_v2.csv")
print("  data/tables/summary_spatial_v2.csv")
print("  data/tables/summary_pattern_v2.csv")
print("  data/tables/summary_task_scores_v2.csv")
print("  data/tables/summary_distance_decay_v2.csv")
print("  data/tables/summary_distance_decay_overview_v2.csv")
print("  data/tables/summary_distance_ratio_overview_v2.csv")