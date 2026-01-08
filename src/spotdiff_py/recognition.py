import cv2
from typing import List
from spotdiff_py.data_models.SpotDiffResult import SpotDiffResult
from spotdiff_py.data_models.SpotDiffRequest import SpotDiffRequest
from spotdiff_py import AlignmentEngine
from spotdiff_py import DifferenceEngine
from spotdiff_py import PanelLocator
from spotdiff_py import ImageNormalizer
from spotdiff_py import ResultComposer


class SpotDiffRecognizer:
    """Main recognizer for spot difference analysis."""

    def __init__(self, config=None):
        """Initializes the recognizer with components."""
        from spotdiff_py import Config
        self.config = config or Config()
        self.normalizer = ImageNormalizer()
        self.locator = PanelLocator()
        self.aligner = AlignmentEngine()
        self.differ = DifferenceEngine()
        self.visualizer = ResultComposer()

    def run(self, request: SpotDiffRequest) -> List[SpotDiffResult]:
        """Processes images and returns spot difference results."""
        raw_images = [cv2.imread(p) for p in request.paths]
        processed = [self.normalizer.apply(img, request.input_type) for img in raw_images]

        if len(processed) == 1:
            panels = self.locator.split_panels(processed[0], self.config)
        else:
            panels = processed

        results: List[SpotDiffResult] = []
        for i in range(0, len(panels) - 1, 2):
            ref = panels[i]
            target = panels[i + 1]

            ref_aligned, target_aligned = self.aligner.align_pair(ref, target)
            mask = self.differ.compute(ref_aligned, target_aligned, self.config)
            overlay, count, bboxes = self.visualizer.highlight(ref_aligned, target_aligned, mask, self.config)

            results.append(SpotDiffResult(ref_aligned, target_aligned, mask, overlay, count, bboxes))

        return results
