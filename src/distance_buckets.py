import numpy as np
from src.mask_builder import build_distance_map


def build_distance_buckets(target_mask: np.ndarray, boundary_mask: np.ndarray, base_radius: int = 8):
    """
    v2.1:
    使用相对 boundary 半径做距离分桶，而不是固定像素阈值。

    near: (r, 3r]
    mid:  (3r, 8r]
    far:  > 8r
    """
    dist = build_distance_map(target_mask)

    occupied = (target_mask > 0) | (boundary_mask > 0)

    r1 = max(int(base_radius), 1)
    r2 = 3 * r1
    r3 = 8 * r1

    near_irrelevant = ((dist > r1) & (dist <= r2) & (~occupied)).astype(np.uint8)
    mid_irrelevant = ((dist > r2) & (dist <= r3) & (~occupied)).astype(np.uint8)
    far_irrelevant = ((dist > r3) & (~occupied)).astype(np.uint8)

    return near_irrelevant, mid_irrelevant, far_irrelevant