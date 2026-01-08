import cv2
from spotdiff_py.config import Config

class ResultComposer:
    """Composes result visualization with highlights."""

    def highlight(self, ref, target, mask, config: Config | None = None):
        """Highlights differences on the target image and returns the overlay, count, and bboxes."""
        cfg = config or Config()
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        output = target.copy()
        bboxes = []
        kept = []
        for c in contours:
            if cv2.contourArea(c) >= cfg.min_contour_area:
                kept.append(c)
                x, y, w, h = cv2.boundingRect(c)
                bboxes.append((x, y, w, h))
                (cx, cy), radius = cv2.minEnclosingCircle(c)
                cv2.circle(output, (int(cx), int(cy)), int(radius) + 10, (0, 0, 255), 3)
        return output, len(kept), bboxes
