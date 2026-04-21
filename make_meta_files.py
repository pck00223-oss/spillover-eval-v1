from pathlib import Path
import json

RAW_DIR = Path("data/raw")

cases = {
    "case_001": {
        "edit_type": "object_replace",
        "benchmark_split": "core",
        "prompt_before": "white cat on a wooden table",
        "prompt_after": "white dog on a wooden table",
        "seed": 2026,
    },
    "case_002": {
        "edit_type": "object_replace",
        "benchmark_split": "core",
        "prompt_before": "red apple in a fruit bowl",
        "prompt_after": "orange fruit in a fruit bowl",
        "seed": 2027,
    },
    "case_003": {
        "edit_type": "object_replace",
        "benchmark_split": "core",
        "prompt_before": "blue sports car on a highway",
        "prompt_after": "blue sports truck on a highway",
        "seed": 2028,
    },
    "case_004": {
        "edit_type": "object_replace",
        "benchmark_split": "core",
        "prompt_before": "painting of a woman with smile",
        "prompt_after": "sculpture of a woman with smile",
        "seed": 2029,
    },
    "case_005": {
        "edit_type": "object_replace",
        "benchmark_split": "core",
        "prompt_before": "cup of black coffee on desk",
        "prompt_after": "cup of black tea on desk",
        "seed": 2030,
    },
    "case_006": {
        "edit_type": "object_replace",
        "benchmark_split": "core",
        "prompt_before": "small purple flower in the grass",
        "prompt_after": "small purple mushroom in the grass",
        "seed": 2031,
    },
    "case_007": {
        "edit_type": "object_replace",
        "benchmark_split": "core",
        "prompt_before": "man reading an old paper book",
        "prompt_after": "man using an old laptop computer",
        "seed": 2032,
    },
    "case_008": {
        "edit_type": "object_replace",
        "benchmark_split": "core",
        "prompt_before": "juicy hamburger with some french fries",
        "prompt_after": "juicy hotdog with some french fries",
        "seed": 2033,
    },
    "case_009": {
        "edit_type": "boundary_sensitive",
        "benchmark_split": "core",
        "prompt_before": "a fluffy teddy bear",
        "prompt_after": "a smooth ceramic bear",
        "seed": 2034,
    },
    "case_011": {
        "edit_type": "boundary_sensitive",
        "benchmark_split": "core",
        "prompt_before": "woman with long blonde hair",
        "prompt_after": "woman with short blonde hair",
        "seed": 2036,
    },
    "case_012": {
        "edit_type": "boundary_sensitive",
        "benchmark_split": "core",
        "prompt_before": "a narrow glass flower vase",
        "prompt_after": "a wide round glass vase",
        "seed": 2037,
    },
    "case_013": {
        "edit_type": "boundary_sensitive",
        "benchmark_split": "core",
        "prompt_before": "cat sitting on a white cloud",
        "prompt_after": "cat with small angel wings cloud",
        "seed": 2038,
    },
    "case_014": {
        "edit_type": "boundary_sensitive",
        "benchmark_split": "core",
        "prompt_before": "a sharp obsidian stone knife",
        "prompt_after": "a blunt obsidian stone knife",
        "seed": 2039,
    },
    "case_015": {
        "edit_type": "boundary_sensitive",
        "benchmark_split": "core",
        "prompt_before": "a closed wooden treasure box",
        "prompt_after": "an opened wooden treasure box",
        "seed": 2040,
    },
    "case_016": {
        "edit_type": "boundary_sensitive",
        "benchmark_split": "core",
        "prompt_before": "photo of librarian wearing no glasses",
        "prompt_after": "photo of librarian wearing round glasses",
        "seed": 2041,
    },
    "case_017": {
        "edit_type": "global_context",
        "benchmark_split": "stress",
        "prompt_before": "hiker walking in a dense forest",
        "prompt_after": "hiker walking in a vast desert",
        "seed": 2042,
    },
    "case_018": {
        "edit_type": "global_context",
        "benchmark_split": "stress",
        "prompt_before": "city skyline during the bright day",
        "prompt_after": "city skyline during the dark night",
        "seed": 2043,
    },
    "case_019": {
        "edit_type": "global_context",
        "benchmark_split": "stress",
        "prompt_before": "lone tree on clear blue sky",
        "prompt_after": "lone tree on cloudy blue sky",
        "seed": 2044,
    },
    "case_020": {
        "edit_type": "global_context",
        "benchmark_split": "stress",
        "prompt_before": "couple relaxing on a sandy beach",
        "prompt_after": "couple relaxing on a snowy beach",
        "seed": 2045,
    },
    "case_021": {
        "edit_type": "global_context",
        "benchmark_split": "stress",
        "prompt_before": "astronaut walking in a city street",
        "prompt_after": "astronaut walking on the moon surface",
        "seed": 2046,
    },
    "case_022": {
        "edit_type": "global_context",
        "benchmark_split": "stress",
        "prompt_before": "a rainy day in city Paris",
        "prompt_after": "a sunny day in city Paris",
        "seed": 2047,
    },
    "case_023": {
        "edit_type": "global_context",
        "benchmark_split": "stress",
        "prompt_before": "flat green field with no mountain",
        "prompt_after": "flat green field with snowy mountain",
        "seed": 2048,
    },
    "case_024": {
        "edit_type": "global_context",
        "benchmark_split": "stress",
        "prompt_before": "a modern glass office building",
        "prompt_after": "a modern marble office building",
        "seed": 2049,
    },
}

def main():
    for case_id, meta in cases.items():
        case_dir = RAW_DIR / case_id
        if not case_dir.exists():
            print(f"[SKIP] {case_id} not found")
            continue

        out = {
            "sample_id": case_id,
            "edit_type": meta["edit_type"],
            "benchmark_split": meta["benchmark_split"],
            "prompt_before": meta["prompt_before"],
            "prompt_after": meta["prompt_after"],
            "seed": meta["seed"],
            "notes": ""
        }

        meta_path = case_dir / "meta.json"
        with open(meta_path, "w", encoding="utf-8") as f:
            json.dump(out, f, ensure_ascii=False, indent=2)

        print(f"[OK] wrote {meta_path}")

if __name__ == "__main__":
    main()