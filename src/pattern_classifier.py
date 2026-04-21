def classify_spillover_pattern(boundary_score: float, irrelevant_score: float,
                               threshold_boundary: float = 10.0,
                               threshold_irrelevant: float = 20.0) -> str:
    if boundary_score < threshold_boundary and irrelevant_score < threshold_irrelevant:
        return "none"
    if boundary_score >= threshold_boundary and irrelevant_score < threshold_irrelevant:
        return "boundary"
    if boundary_score < threshold_boundary and irrelevant_score >= threshold_irrelevant:
        return "global_tone"
    return "mixed"
