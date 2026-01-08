from dataclasses import dataclass

@dataclass
class SpotDiffRequest:
    """Request data for spot difference analysis."""
    paths: list[str]
    input_type: str = "auto"  # "camera", "scanner", "digital"
