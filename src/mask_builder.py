import cv2
import numpy as np

from config import BOUNDARY_RADIUS_RATIO, MIN_BOUNDARY_RADIUS, MAX_BOUNDARY_RADIUS

def compute_boundary_radius(height: int, width: int, ratio: float = BOUNDARY_RADIUS_RATIO) -> int:
    r = int(round(min(height, width) * ratio))
    r = max(MIN_BOUNDARY_RADIUS, r)
    r = min(MAX_BOUNDARY_RADIUS, r)
    return r

def build_boundary_mask(target_mask, radius: int):
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * radius + 1, 2 * radius + 1))
    dilated = cv2.dilate(target_mask.astype(np.uint8), kernel, iterations=1)
    boundary = np.clip(dilated - target_mask.astype(np.uint8), 0, 1)
    return boundary.astype(np.uint8)

def build_irrelevant_mask(target_mask, boundary_mask):
    occupied = np.clip(target_mask.astype(np.uint8) + boundary_mask.astype(np.uint8), 0, 1)
    irrelevant = 1 - occupied
    return irrelevant.astype(np.uint8)

def build_distance_map(target_mask):
    inv = 1 - target_mask.astype(np.uint8)
    dist = cv2.distanceTransform(inv, cv2.DIST_L2, 5)
    return dist

def build_near_mid_far_masks(target_mask):
    dist = build_distance_map(target_mask)
    near = ((dist > 0) & (dist <= 24)).astype(np.uint8)
    mid = ((dist > 24) & (dist <= 64)).astype(np.uint8)
    far = (dist > 64).astype(np.uint8)
    return near, mid, far
