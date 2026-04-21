import json
from pathlib import Path
import pandas as pd

ROOT = Path(".")
RAW_DIR = ROOT / "data" / "raw"
TABLE_DIR = ROOT / "data" / "tables"
REGISTRY_PATH = TABLE_DIR / "case_registry.csv"
REPORT_PATH = TABLE_DIR / "registry_check_report.csv"

REQUIRED_FILES = ["original.png", "edited.png", "target_mask.png", "meta.json"]

def load_json(path: Path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def main():
    if not REGISTRY_PATH.exists():
        raise FileNotFoundError(f"Missing registry file: {REGISTRY_PATH}")

    registry = pd.read_csv(REGISTRY_PATH)
    registry["sample_id"] = registry["sample_id"].astype(str).str.strip()
    registry["edit_type"] = registry["edit_type"].astype(str).str.strip()

    registry_map = {
        row["sample_id"]: row
        for _, row in registry.iterrows()
    }

    raw_case_dirs = sorted([p for p in RAW_DIR.iterdir() if p.is_dir() and p.name.startswith("case_")]) if RAW_DIR.exists() else []
    raw_case_ids = {p.name for p in raw_case_dirs}
    registry_case_ids = set(registry_map.keys())

    rows = []

    # A. registry 有，但 raw 里没有
    for sample_id in sorted(registry_case_ids - raw_case_ids):
        rows.append({
            "sample_id": sample_id,
            "severity": "WARN",
            "issue_type": "registry_only",
            "message": "Listed in case_registry.csv but folder missing in data/raw",
            "registry_edit_type": registry_map[sample_id]["edit_type"],
            "meta_edit_type": "",
            "folder_exists": "no",
            "meta_exists": "no",
            "original_exists": "no",
            "edited_exists": "no",
            "target_mask_exists": "no",
        })

    # B. raw 有，但 registry 没有
    for sample_id in sorted(raw_case_ids - registry_case_ids):
        case_dir = RAW_DIR / sample_id
        rows.append({
            "sample_id": sample_id,
            "severity": "ERROR",
            "issue_type": "raw_only",
            "message": "Folder exists in data/raw but missing in case_registry.csv",
            "registry_edit_type": "",
            "meta_edit_type": "",
            "folder_exists": "yes",
            "meta_exists": "yes" if (case_dir / "meta.json").exists() else "no",
            "original_exists": "yes" if (case_dir / "original.png").exists() else "no",
            "edited_exists": "yes" if (case_dir / "edited.png").exists() else "no",
            "target_mask_exists": "yes" if (case_dir / "target_mask.png").exists() else "no",
        })

    # C. 检查 raw 里实际存在的 case
    for case_dir in raw_case_dirs:
        sample_id = case_dir.name
        meta_path = case_dir / "meta.json"
        original_path = case_dir / "original.png"
        edited_path = case_dir / "edited.png"
        target_mask_path = case_dir / "target_mask.png"

        registry_row = registry_map.get(sample_id, None)
        registry_edit_type = registry_row["edit_type"] if registry_row is not None else ""

        missing_files = [name for name in REQUIRED_FILES if not (case_dir / name).exists()]
        if missing_files:
            rows.append({
                "sample_id": sample_id,
                "severity": "ERROR",
                "issue_type": "missing_files",
                "message": f"Missing files: {', '.join(missing_files)}",
                "registry_edit_type": registry_edit_type,
                "meta_edit_type": "",
                "folder_exists": "yes",
                "meta_exists": "yes" if meta_path.exists() else "no",
                "original_exists": "yes" if original_path.exists() else "no",
                "edited_exists": "yes" if edited_path.exists() else "no",
                "target_mask_exists": "yes" if target_mask_path.exists() else "no",
            })
            continue

        try:
            meta = load_json(meta_path)
        except Exception as e:
            rows.append({
                "sample_id": sample_id,
                "severity": "ERROR",
                "issue_type": "meta_invalid",
                "message": f"meta.json parse failed: {e}",
                "registry_edit_type": registry_edit_type,
                "meta_edit_type": "",
                "folder_exists": "yes",
                "meta_exists": "yes",
                "original_exists": "yes",
                "edited_exists": "yes",
                "target_mask_exists": "yes",
            })
            continue

        meta_sample_id = str(meta.get("sample_id", "")).strip()
        meta_edit_type = str(meta.get("edit_type", "")).strip()
        prompt_before = str(meta.get("prompt_before", "")).strip()
        prompt_after = str(meta.get("prompt_after", "")).strip()

        # sample_id 检查
        if meta_sample_id != sample_id:
            rows.append({
                "sample_id": sample_id,
                "severity": "ERROR",
                "issue_type": "sample_id_mismatch",
                "message": f"Folder name is {sample_id}, but meta.sample_id is {meta_sample_id}",
                "registry_edit_type": registry_edit_type,
                "meta_edit_type": meta_edit_type,
                "folder_exists": "yes",
                "meta_exists": "yes",
                "original_exists": "yes",
                "edited_exists": "yes",
                "target_mask_exists": "yes",
            })

        # edit_type 检查
        if registry_edit_type and meta_edit_type != registry_edit_type:
            rows.append({
                "sample_id": sample_id,
                "severity": "ERROR",
                "issue_type": "edit_type_mismatch",
                "message": f"Registry edit_type={registry_edit_type}, meta edit_type={meta_edit_type}",
                "registry_edit_type": registry_edit_type,
                "meta_edit_type": meta_edit_type,
                "folder_exists": "yes",
                "meta_exists": "yes",
                "original_exists": "yes",
                "edited_exists": "yes",
                "target_mask_exists": "yes",
            })

        # prompt 检查
        if prompt_before == "" or prompt_after == "":
            rows.append({
                "sample_id": sample_id,
                "severity": "WARN",
                "issue_type": "prompt_missing",
                "message": "prompt_before or prompt_after is empty in meta.json",
                "registry_edit_type": registry_edit_type,
                "meta_edit_type": meta_edit_type,
                "folder_exists": "yes",
                "meta_exists": "yes",
                "original_exists": "yes",
                "edited_exists": "yes",
                "target_mask_exists": "yes",
            })

        # 如果完全没问题，也记一行 OK，方便你总览
        if (
            meta_sample_id == sample_id and
            (not registry_edit_type or meta_edit_type == registry_edit_type) and
            prompt_before != "" and
            prompt_after != ""
        ):
            rows.append({
                "sample_id": sample_id,
                "severity": "OK",
                "issue_type": "ok",
                "message": "Registry, meta.json, and required files are consistent",
                "registry_edit_type": registry_edit_type,
                "meta_edit_type": meta_edit_type,
                "folder_exists": "yes",
                "meta_exists": "yes",
                "original_exists": "yes",
                "edited_exists": "yes",
                "target_mask_exists": "yes",
            })

    report = pd.DataFrame(rows)
    if not report.empty:
        report = report.sort_values(by=["severity", "sample_id", "issue_type"], ascending=[True, True, True])

    TABLE_DIR.mkdir(parents=True, exist_ok=True)
    report.to_csv(REPORT_PATH, index=False, encoding="utf-8-sig")

    print(f"Saved: {REPORT_PATH}")
    print("\n=== Summary ===")
    if report.empty:
        print("No issues found.")
    else:
        print(report["severity"].value_counts(dropna=False))
        print("\n=== Non-OK Rows ===")
        print(report.loc[report["severity"] != "OK", ["sample_id", "severity", "issue_type", "message"]])

if __name__ == "__main__":
    main()
