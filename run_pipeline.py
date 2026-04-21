import json
from pathlib import Path

import pandas as pd

from config import RAW_DATA_DIR, PROCESSED_DATA_DIR, TABLE_DIR
from src.io_utils import load_image, load_mask, list_case_dirs, load_sample_meta, save_mask, save_json
from src.mask_builder import compute_boundary_radius, build_boundary_mask, build_irrelevant_mask
from src.metrics_boundary import (
    compute_ssim_on_mask as compute_boundary_ssim,
    compute_color_diff_on_mask,
    compute_gradient_diff_on_mask,
    compute_boundary_spillover_score
)
from src.metrics_irrelevant import (
    compute_ssim_on_mask as compute_irrelevant_ssim,
    compute_mse_on_mask,
    compute_irrelevant_spillover_score
)
from src.pattern_classifier import classify_spillover_pattern
from src.visualization import make_diff_map, plot_case_panel

def process_one_case(case_dir: Path):
    meta = load_sample_meta(case_dir)
    source_img = load_image(meta.source_image_path)
    edited_img = load_image(meta.edited_image_path)
    target_mask = load_mask(meta.target_mask_path)

    h, w = target_mask.shape
    radius = compute_boundary_radius(h, w)
    boundary_mask = build_boundary_mask(target_mask, radius)
    irrelevant_mask = build_irrelevant_mask(target_mask, boundary_mask)

    case_out_dir = PROCESSED_DATA_DIR / meta.sample_id
    case_out_dir.mkdir(parents=True, exist_ok=True)

    save_mask(case_out_dir / "boundary_mask.png", boundary_mask)
    save_mask(case_out_dir / "irrelevant_mask.png", irrelevant_mask)

    ssim_b = compute_boundary_ssim(source_img, edited_img, boundary_mask)
    color_b = compute_color_diff_on_mask(source_img, edited_img, boundary_mask)
    grad_b = compute_gradient_diff_on_mask(source_img, edited_img, boundary_mask)
    boundary_score = compute_boundary_spillover_score(ssim_b, color_b, grad_b)

    ssim_i = compute_irrelevant_ssim(source_img, edited_img, irrelevant_mask)
    mse_i = compute_mse_on_mask(source_img, edited_img, irrelevant_mask)
    irrelevant_score = compute_irrelevant_spillover_score(ssim_i, mse_i)

    pattern = classify_spillover_pattern(boundary_score, irrelevant_score)

    diff_map = make_diff_map(source_img, edited_img)
    plot_case_panel(
        source_img, edited_img, target_mask, boundary_mask, irrelevant_mask, diff_map,
        save_path=case_out_dir / "panel.png"
    )

    metrics = {
        "sample_id": meta.sample_id,
        "edit_type": meta.edit_type,
        "prompt_before": meta.prompt_before,
        "prompt_after": meta.prompt_after,
        "radius": radius,
        "ssim_boundary": ssim_b,
        "color_diff_boundary": color_b,
        "grad_diff_boundary": grad_b,
        "boundary_score": boundary_score,
        "ssim_irrelevant": ssim_i,
        "mse_irrelevant": mse_i,
        "irrelevant_score": irrelevant_score,
        "spillover_pattern": pattern,
    }

    save_json(case_out_dir / "metrics.json", metrics)
    return metrics

def main():
    case_dirs = list_case_dirs(RAW_DATA_DIR)
    if not case_dirs:
        print("No cases found in data/raw")
        return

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
        df.to_csv(TABLE_DIR / "results.csv", index=False, encoding="utf-8-sig")
        print("Saved: data/tables/results.csv")

if __name__ == "__main__":
    main()
