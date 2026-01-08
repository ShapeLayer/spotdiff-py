import cv2
import numpy as np
from spotdiff_py import Config


class DifferenceEngine:
    """Computes difference mask between two images."""

    def compute(self, img1, img2, config: Config=Config()):
        """Computes and returns the difference mask."""
        g1 = cv2.cvtColor(img1, cv2.COLOR_BGR2GRAY)
        g2 = cv2.cvtColor(img2, cv2.COLOR_BGR2GRAY)

        diff = cv2.absdiff(g1, g2)
        _, thresh = cv2.threshold(cv2.medianBlur(diff, 5), config.diff_threshold, 255, cv2.THRESH_BINARY)
        

        kernel = np.ones((5, 5), np.uint8)
        thresh = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)

        contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        rects = [cv2.boundingRect(c) for c in contours if cv2.contourArea(c) > config.min_contour_area]

        merged_rects = self._merge_overlapping(rects)

        merged_mask = np.zeros_like(thresh)
        for x, y, w, h in merged_rects:
            cv2.rectangle(merged_mask, (x, y), (x + w, y + h), 255, -1)

        return merged_mask

    def _merge_overlapping(self, rects):
        """Merges overlapping rectangles."""
        def intersects(a, b):
            ax, ay, aw, ah = a
            bx, by, bw, bh = b
            return not (ax + aw < bx or bx + bw < ax or ay + ah < by or by + bh < ay)

        merged = rects[:]
        changed = True
        while changed:
            changed = False
            result = []
            used = [False] * len(merged)
            for i in range(len(merged)):
                if used[i]:
                    continue
                mx, my, mw, mh = merged[i]
                for j in range(i + 1, len(merged)):
                    if used[j]:
                        continue
                    if intersects((mx, my, mw, mh), merged[j]):
                        changed = True
                        used[j] = True
                        bx, by, bw, bh = merged[j]
                        nx = min(mx, bx)
                        ny = min(my, by)
                        nw = max(mx + mw, bx + bw) - nx
                        nh = max(my + mh, by + bh) - ny
                        mx, my, mw, mh = nx, ny, nw, nh
                used[i] = True
                result.append((mx, my, mw, mh))
            merged = result
        return merged
