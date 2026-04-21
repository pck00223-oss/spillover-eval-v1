from pathlib import Path
from io import BytesIO

import numpy as np
from PIL import Image
from rembg import remove

RAW_DIR = Path("data/raw")

# 只先处理你主分析候选样本
KEEP_CASES = {
    "case_001", "case_002", "case_003", "case_005",
    "case_008", "case_009", "case_014", "case_015"
}

def make_mask_from_original(original_path: Path, save_path: Path):
    img = Image.open(original_path).convert("RGBA")

    output = remove(img)
    if isinstance(output, bytes):
        output = Image.open(BytesIO(output)).convert("RGBA")
    else:
        output = output.convert("RGBA")

    alpha = np.array(output.split()[-1])

    # 二值化
    mask = (alpha > 20).astype(np.uint8) * 255

    # 去掉太小碎块
    from scipy import ndimage
    labeled, num = ndimage.label(mask > 0)
    if num > 1:
        sizes = ndimage.sum(mask > 0, labeled, range(1, num + 1))
        largest = np.argmax(sizes) + 1
        mask = np.where(labeled == largest, 255, 0).astype(np.uint8)

    Image.fromarray(mask).save(save_path)

def main():
    for case_dir in sorted(RAW_DIR.iterdir()):
        if not case_dir.is_dir():
            continue
        if case_dir.name not in KEEP_CASES:
            continue

        original_path = case_dir / "original.png"
        save_path = case_dir / "target_mask.png"

        if not original_path.exists():
            print(f"[SKIP] {case_dir.name}: missing original.png")
            continue

        try:
            make_mask_from_original(original_path, save_path)
            print(f"[OK] {case_dir.name}")
        except Exception as e:
            print(f"[FAIL] {case_dir.name}: {e}")

if __name__ == "__main__":
    main()