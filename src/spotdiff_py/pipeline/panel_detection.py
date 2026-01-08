import cv2
from spotdiff_py import Config


class PanelLocator:
    """Detects and splits panels in an image."""

    def split_panels(self, img, config: Config=Config()):
        """Splits the image into panels and returns the list of panel images."""
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        blurred = cv2.GaussianBlur(gray, config.gaussian_ksize, 0)
        edged = cv2.Canny(blurred, 50, 150)

        contours, _ = cv2.findContours(edged, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        contours = sorted(contours, key=cv2.contourArea, reverse=True)[:2]

        panels = []
        bboxes = []
        H, W = img.shape[:2]
        area_img = H * W

        for c in contours:
            x, y, w, h = cv2.boundingRect(c)
            area = w * h
            # Ignore very small noise (discard if less than 15% of the total area)
            if area < area_img * 0.15:
                continue

            pad = int(min(w, h) * 0.03)
            x0 = max(0, x - pad)
            y0 = max(0, y - pad)
            x1 = min(W, x + w + pad)
            y1 = min(H, y + h + pad)
            bboxes.append((x0, y0, x1 - x0, y1 - y0))
            panels.append(img[y0:y1, x0:x1])

        # Determine horizontal/vertical layout (horizontal if x-coordinate difference is large, vertical if y-coordinate difference is large)
        if len(bboxes) == 2:
            dx = abs(bboxes[0][0] - bboxes[1][0])
            dy = abs(bboxes[0][1] - bboxes[1][1])
            if dx > dy:  # Horizontal layout
                panels = sorted(zip(bboxes, panels), key=lambda x: x[0][0])
            else:  # Vertical layout
                panels = sorted(zip(bboxes, panels), key=lambda x: x[0][1])
            return [p[1] for p in panels]

        # Force split in half if splitting fails (safe path to prevent noise/cropping issues)
        h, w = img.shape[:2]
        if w > h:
            mid = w // 2
            return [img[:, :mid], img[:, mid:]]
        else:
            mid = h // 2
            return [img[:mid, :], img[mid:, :]]
