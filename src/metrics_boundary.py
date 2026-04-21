import numpy as np
from skimage.metrics import structural_similarity as ssim

def _masked_pixels(img, mask):
    mask = mask.astype(bool)
    if img.ndim == 3:
        return img[mask]
    return img[mask]

def compute_ssim_on_mask(source_img, edited_img, mask) -> float:
    mask = mask.astype(np.uint8)
    if mask.sum() == 0:
        return 1.0
    ssim_map = ssim(source_img, edited_img, channel_axis=2, full=True, data_range=255)[1]
    return float(ssim_map[mask > 0].mean())

def compute_color_diff_on_mask(source_img, edited_img, mask) -> float:
    src = source_img.astype(np.float32)
    edt = edited_img.astype(np.float32)
    diff = np.abs(src - edt).mean(axis=2)
    if mask.sum() == 0:
        return 0.0
    return float(diff[mask > 0].mean())

def compute_gradient_diff_on_mask(source_img, edited_img, mask) -> float:
    src_gray = source_img.mean(axis=2).astype(np.float32)
    edt_gray = edited_img.mean(axis=2).astype(np.float32)

    src_gx, src_gy = np.gradient(src_gray)
    edt_gx, edt_gy = np.gradient(edt_gray)

    src_mag = np.sqrt(src_gx ** 2 + src_gy ** 2)
    edt_mag = np.sqrt(edt_gx ** 2 + edt_gy ** 2)

    diff = np.abs(src_mag - edt_mag)
    if mask.sum() == 0:
        return 0.0
    return float(diff[mask > 0].mean())

def compute_boundary_spillover_score(ssim_b, color_b, grad_b, alpha=1.0, beta=1.0, gamma=1.0) -> float:
    return float(alpha * (1.0 - ssim_b) + beta * color_b + gamma * grad_b)
