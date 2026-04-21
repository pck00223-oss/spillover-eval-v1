from dataclasses import dataclass
from pathlib import Path
from typing import Optional

@dataclass
class SampleMeta:
    sample_id: str
    edit_type: str
    prompt_before: str
    prompt_after: str
    source_image_path: Path
    edited_image_path: Path
    target_mask_path: Path
    seed: Optional[int] = None
    notes: str = ""

@dataclass
class RegionMetrics:
    sample_id: str
    target_success: str
    ssim_boundary: float
    color_diff_boundary: float
    grad_diff_boundary: float
    ssim_irrelevant: float
    mse_irrelevant: float
    spillover_pattern: str
