def evaluate_target_success_manual(label: str) -> str:
    allowed = {"success", "partial", "fail"}
    if label not in allowed:
        raise ValueError(f"label must be one of {allowed}")
    return label
