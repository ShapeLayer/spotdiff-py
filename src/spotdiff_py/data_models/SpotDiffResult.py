from dataclasses import dataclass, field
import numpy as np
import cv2

@dataclass
class SpotDiffResult:
    """Result data for spot difference analysis."""
    reference: np.ndarray
    target: np.ndarray
    diff_mask: np.ndarray
    overlay: np.ndarray
    diff_count: int
    bboxes: list = field(default_factory=list)
    metadata: dict = field(default_factory=dict)

    def save(self, output_path: str):
        """Saves the overlay image to the specified path."""
        cv2.imwrite(output_path, self.overlay)
