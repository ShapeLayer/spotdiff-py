import cv2


class ImageNormalizer:
    """Normalizes images based on input mode."""

    def apply(self, img, mode="camera"):
        """Applies normalization to the image and returns the processed image."""
        if mode == "camera":
            # 1. Color equalization (White Balance)
            result = cv2.cvtColor(img, cv2.COLOR_BGR2LAB)
            l, a, b = cv2.split(result)
            clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8,8))
            l = clahe.apply(l)
            result = cv2.merge((l, a, b))
            img = cv2.cvtColor(result, cv2.COLOR_LAB2BGR)
        elif mode == "scanner":
            # 2. Noise removal (Median Blur) and contrast optimization
            img = cv2.medianBlur(img, 3)
            img = cv2.normalize(img, None, 0, 255, cv2.NORM_MINMAX)
        return img
