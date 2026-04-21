import numpy as np
from skimage.metrics import structural_similarity as ssim

def compute_ssim_on_mask(source_img, edited_img, mask) -> float:
    if mask.sum() == 0:
        return 1.0
    ssim_map = ssim(source_img, edited_img, channel_axis=2, full=True, data_range=255)[1]
    return float(ssim_map[mask > 0].mean())

def compute_mse_on_mask(source_img, edited_img, mask) -> float:
    src = source_img.astype(np.float32)
    edt = edited_img.astype(np.float32)
    diff = ((src - edt) ** 2).mean(axis=2)
    if mask.sum() == 0:
        return 0.0
    return float(diff[mask > 0].mean())

def compute_irrelevant_spillover_score(ssim_i, mse_i, lambda1=1.0, lambda2=1.0) -> float:
    return float(lambda1 * (1.0 - ssim_i) + lambda2 * mse_i)
