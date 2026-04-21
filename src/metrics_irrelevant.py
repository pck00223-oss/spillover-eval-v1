import numpy as np
from skimage.metrics import structural_similarity as structural_ssim


def _crop_to_mask_bbox(mask: np.ndarray):
    ys, xs = np.where(mask > 0)
    if len(xs) == 0:
        return None
    return ys.min(), ys.max() + 1, xs.min(), xs.max() + 1


def compute_ssim_on_mask(source_image: np.ndarray, edited_image: np.ndarray, mask: np.ndarray):
    mask_bool = mask > 0
    if mask_bool.sum() == 0:
        return np.nan

    bbox = _crop_to_mask_bbox(mask_bool)
    y0, y1, x0, x1 = bbox

    src = source_image[y0:y1, x0:x1].copy()
    edt = edited_image[y0:y1, x0:x1].copy()
    m = mask_bool[y0:y1, x0:x1]

    edt_for_ssim = edt.copy()
    edt_for_ssim[~m] = src[~m]

    return float(
        structural_ssim(
            src,
            edt_for_ssim,
            channel_axis=2,
            data_range=255
        )
    )


def compute_mse_on_mask(source_image: np.ndarray, edited_image: np.ndarray, mask: np.ndarray):
    mask_bool = mask > 0
    if mask_bool.sum() == 0:
        return np.nan

    diff = source_image[mask_bool].astype(np.float32) - edited_image[mask_bool].astype(np.float32)
    return float(np.mean(diff ** 2))


def compute_mad_on_mask(source_image: np.ndarray, edited_image: np.ndarray, mask: np.ndarray):
    mask_bool = mask > 0
    if mask_bool.sum() == 0:
        return np.nan

    diff = source_image[mask_bool].astype(np.float32) - edited_image[mask_bool].astype(np.float32)
    return float(np.mean(np.abs(diff)))


def compute_irrelevant_spillover_score(ssim_irrelevant: float, mse_irrelevant: float):
    if np.isnan(ssim_irrelevant) or np.isnan(mse_irrelevant):
        return np.nan
    return float((1.0 - ssim_irrelevant) + mse_irrelevant / 100.0)


def evaluate_region(source_image: np.ndarray, edited_image: np.ndarray, region_mask: np.ndarray):
    pixel_count = int((region_mask > 0).sum())
    if pixel_count == 0:
        return {
            "ssim": np.nan,
            "mse": np.nan,
            "mad": np.nan,
            "pixel_count": 0,
        }

    return {
        "ssim": compute_ssim_on_mask(source_image, edited_image, region_mask),
        "mse": compute_mse_on_mask(source_image, edited_image, region_mask),
        "mad": compute_mad_on_mask(source_image, edited_image, region_mask),
        "pixel_count": pixel_count,
    }