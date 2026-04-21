from pathlib import Path

import pandas as pd

from config import RAW_DATA_DIR, PROCESSED_DATA_DIR, TABLE_DIR
from src.distance_buckets import build_distance_buckets
from src.io_utils import (
    load_image,
    load_mask,
    list_case_dirs,
    load_sample_meta,
    save_mask,
    save_json
)
from src.mask_builder import (
    compute_boundary_radius,
    build_boundary_mask,
    build_irrelevant_mask
)
from src.metrics_boundary import (
    compute_ssim_on_mask as compute_boundary_ssim,
    compute_color_diff_on_mask,
    compute_gradient_diff_on_mask,
    compute_boundary_spillover_score
)
from src.metrics_irrelevant import (
    compute_ssim_on_mask as compute_irrelevant_ssim,
    compute_mse_on_mask,
    compute_irrelevant_spillover_score,
    evaluate_region
)
from src.pattern_classifier import classify_spillover_pattern
from src.visualization import make_diff_map, plot_case_panel


CASE_REGISTRY_PATH = TABLE_DIR / "case_registry.csv"
RESULTS_V2_PATH = TABLE_DIR / "results_v2.csv"


def load_core_case_ids():
    """
    从 case_registry.csv 中读取 v2 的 core 集。
    只保留 benchmark_split == core 且 keep_for_main == yes 的样本。
    """
    if not CASE_REGISTRY_PATH.exists():
        print("Warning: case_registry.csv not found, fallback to all cases.")
        return None

    df = pd.read_csv(CASE_REGISTRY_PATH)
    df["benchmark_split"] = df["benchmark_split"].astype(str).str.strip().str.lower()
    df["keep_for_main"] = df["keep_for_main"].astype(str).str.strip().str.lower()

    core_ids = set(
        df.loc[
            (df["benchmark_split"] == "core") &
            (df["keep_for_main"] == "yes"),
            "sample_id"
        ].astype(str).tolist()
    )
    return core_ids


def process_one_case(case_dir: Path):
    meta = load_sample_meta(case_dir)

    source_img = load_image(meta.source_image_path)
    edited_img = load_image(meta.edited_image_path)
    target_mask = load_mask(meta.target_mask_path)

    h, w = target_mask.shape
    radius = compute_boundary_radius(h, w)

    boundary_mask = build_boundary_mask(target_mask, radius)
    irrelevant_mask = build_irrelevant_mask(target_mask, boundary_mask)

    # v2.1: 使用相对半径构建距离分桶
    near_irrelevant_mask, mid_irrelevant_mask, far_irrelevant_mask = build_distance_buckets(
        target_mask,
        boundary_mask,
        base_radius=radius
    )

    case_out_dir = PROCESSED_DATA_DIR / meta.sample_id
    case_out_dir.mkdir(parents=True, exist_ok=True)

    # 保存所有 mask，便于后续检查
    save_mask(case_out_dir / "target_mask.png", target_mask)
    save_mask(case_out_dir / "boundary_mask.png", boundary_mask)
    save_mask(case_out_dir / "irrelevant_mask.png", irrelevant_mask)
    save_mask(case_out_dir / "near_irrelevant_mask.png", near_irrelevant_mask)
    save_mask(case_out_dir / "mid_irrelevant_mask.png", mid_irrelevant_mask)
    save_mask(case_out_dir / "far_irrelevant_mask.png", far_irrelevant_mask)

    # v1 boundary 指标
    ssim_b = compute_boundary_ssim(source_img, edited_img, boundary_mask)
    color_b = compute_color_diff_on_mask(source_img, edited_img, boundary_mask)
    grad_b = compute_gradient_diff_on_mask(source_img, edited_img, boundary_mask)
    boundary_score = compute_boundary_spillover_score(ssim_b, color_b, grad_b)

    # v1 irrelevant 总区指标
    ssim_i = compute_irrelevant_ssim(source_img, edited_img, irrelevant_mask)
    mse_i = compute_mse_on_mask(source_img, edited_img, irrelevant_mask)
    irrelevant_score = compute_irrelevant_spillover_score(ssim_i, mse_i)

    # v2 distance buckets
    near_metrics = evaluate_region(source_img, edited_img, near_irrelevant_mask)
    mid_metrics = evaluate_region(source_img, edited_img, mid_irrelevant_mask)
    far_metrics = evaluate_region(source_img, edited_img, far_irrelevant_mask)

    pattern = classify_spillover_pattern(boundary_score, irrelevant_score)

    diff_map = make_diff_map(source_img, edited_img)
    plot_case_panel(
        source_img,
        edited_img,
        target_mask,
        boundary_mask,
        irrelevant_mask,
        diff_map,
        save_path=case_out_dir / "panel.png"
    )

    metrics = {
        "sample_id": meta.sample_id,
        "edit_type": meta.edit_type,
        "prompt_before": meta.prompt_before,
        "prompt_after": meta.prompt_after,
        "radius": radius,

        # v1 boundary
        "ssim_boundary": ssim_b,
        "color_diff_boundary": color_b,
        "grad_diff_boundary": grad_b,
        "boundary_score": boundary_score,

        # v1 irrelevant total
        "ssim_irrelevant": ssim_i,
        "mse_irrelevant": mse_i,
        "irrelevant_score": irrelevant_score,

        # v2 distance buckets
        "near_irrelevant_ssim": near_metrics["ssim"],
        "near_irrelevant_mse": near_metrics["mse"],
        "near_irrelevant_mad": near_metrics["mad"],
        "near_irrelevant_pixels": near_metrics["pixel_count"],

        "mid_irrelevant_ssim": mid_metrics["ssim"],
        "mid_irrelevant_mse": mid_metrics["mse"],
        "mid_irrelevant_mad": mid_metrics["mad"],
        "mid_irrelevant_pixels": mid_metrics["pixel_count"],

        "far_irrelevant_ssim": far_metrics["ssim"],
        "far_irrelevant_mse": far_metrics["mse"],
        "far_irrelevant_mad": far_metrics["mad"],
        "far_irrelevant_pixels": far_metrics["pixel_count"],

        "spillover_pattern": pattern,
    }

    save_json(case_out_dir / "metrics_v2.json", metrics)
    return metrics


def main():
    case_dirs = list_case_dirs(RAW_DATA_DIR)
    if not case_dirs:
        print("No cases found in data/raw")
        return

    core_ids = load_core_case_ids()

    if core_ids is not None:
        case_dirs = [p for p in case_dirs if p.name in core_ids]
        print(f"V2 core cases to process: {[p.name for p in case_dirs]}")

    all_metrics = []
    for case_dir in case_dirs:
        try:
            metrics = process_one_case(case_dir)
            all_metrics.append(metrics)
            print(f"Processed: {case_dir.name}")
        except Exception as e:
            print(f"Failed: {case_dir.name} -> {e}")

    if all_metrics:
        TABLE_DIR.mkdir(parents=True, exist_ok=True)
        df = pd.DataFrame(all_metrics)
        df.to_csv(RESULTS_V2_PATH, index=False, encoding="utf-8-sig")
        print(f"Saved: {RESULTS_V2_PATH}")


if __name__ == "__main__":
    main()