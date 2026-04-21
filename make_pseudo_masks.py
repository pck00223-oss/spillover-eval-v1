from pathlib import Path
import cv2
import numpy as np

RAW_DIR = Path("data/raw")

def make_mask_from_diff(original_path: Path, edited_path: Path, save_path: Path):
    img1 = cv2.imread(str(original_path), cv2.IMREAD_COLOR)
    img2 = cv2.imread(str(edited_path), cv2.IMREAD_COLOR)

    if img1 is None or img2 is None:
        raise FileNotFoundError(f"Missing image: {original_path} or {edited_path}")

    if img1.shape != img2.shape:
        raise ValueError(f"Shape mismatch: {original_path.name} vs {edited_path.name}")

    diff = cv2.absdiff(img1, img2)
    gray = cv2.cvtColor(diff, cv2.COLOR_BGR2GRAY)

    # 轻度平滑，减少噪声
    gray = cv2.GaussianBlur(gray, (5, 5), 0)

    # Otsu 自动阈值
    _, mask = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

    # 形态学闭运算，连通局部区域
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel, iterations=2)

    # 再膨胀一点，避免目标漏边
    mask = cv2.dilate(mask, kernel, iterations=1)

    # 保留最大连通域，减少背景噪声
    num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(mask, connectivity=8)
    if num_labels > 1:
        largest_idx = 1 + np.argmax(stats[1:, cv2.CC_STAT_AREA])
        mask = np.where(labels == largest_idx, 255, 0).astype(np.uint8)

    save_path.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(save_path), mask)

def main():
    case_dirs = sorted([p for p in RAW_DIR.iterdir() if p.is_dir()])
    for case_dir in case_dirs:
        original_path = case_dir / "original.png"
        edited_path = case_dir / "edited.png"
        mask_path = case_dir / "target_mask.png"

        try:
            make_mask_from_diff(original_path, edited_path, mask_path)
            print(f"[OK] {case_dir.name}")
        except Exception as e:
            print(f"[FAIL] {case_dir.name}: {e}")

if __name__ == "__main__":
    main()