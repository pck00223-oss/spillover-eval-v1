import json
from pathlib import Path
from typing import List

import cv2
import numpy as np

from src.schemas import SampleMeta

def load_image(path: str):
    img = cv2.imread(str(path), cv2.IMREAD_COLOR)
    if img is None:
        raise FileNotFoundError(f"Image not found: {path}")
    return cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

def load_mask(path: str):
    mask = cv2.imread(str(path), cv2.IMREAD_GRAYSCALE)
    if mask is None:
        raise FileNotFoundError(f"Mask not found: {path}")
    return (mask > 127).astype(np.uint8)

def save_image(path: str, image):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    img = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
    cv2.imwrite(str(path), img)

def save_mask(path: str, mask):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(path), (mask.astype(np.uint8) * 255))

def save_json(path: str, obj: dict):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)

def load_json(path: str) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def list_case_dirs(raw_data_dir: str) -> List[Path]:
    root = Path(raw_data_dir)
    if not root.exists():
        return []
    return [p for p in root.iterdir() if p.is_dir()]

def load_sample_meta(case_dir: str | Path) -> SampleMeta:
    case_dir = Path(case_dir)
    meta_path = case_dir / "meta.json"
    if not meta_path.exists():
        raise FileNotFoundError(f"meta.json not found in {case_dir}")

    meta = load_json(meta_path)

    source_image_path = case_dir / "original.png"
    edited_image_path = case_dir / "edited.png"
    target_mask_path = case_dir / "target_mask.png"

    for p in [source_image_path, edited_image_path, target_mask_path]:
        if not p.exists():
            raise FileNotFoundError(f"Required file not found: {p}")

    return SampleMeta(
        sample_id=meta["sample_id"],
        edit_type=meta["edit_type"],
        prompt_before=meta["prompt_before"],
        prompt_after=meta["prompt_after"],
        source_image_path=source_image_path,
        edited_image_path=edited_image_path,
        target_mask_path=target_mask_path,
        seed=meta.get("seed"),
        notes=meta.get("notes", "")
    )
