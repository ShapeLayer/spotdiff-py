import cv2
import numpy as np


class AlignmentEngine:
    """Aligns images using ORB feature detection and homography."""

    def align_pair(self, img1, img2):
        """Aligns img1 to img2 using feature matching and returns the aligned img1 and img2."""
        orb = cv2.ORB_create(1000)
        kp1, des1 = orb.detectAndCompute(img1, None)
        kp2, des2 = orb.detectAndCompute(img2, None)

        bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
        matches = sorted(bf.match(des1, des2), key=lambda x: x.distance)

        src_pts = np.float32([kp1[m.queryIdx].pt for m in matches]).reshape(-1, 1, 2)
        dst_pts = np.float32([kp2[m.trainIdx].pt for m in matches]).reshape(-1, 1, 2)

        matrix, _ = cv2.findHomography(src_pts, dst_pts, cv2.RANSAC, 5.0)
        h, w, _ = img2.shape
        aligned_img = cv2.warpPerspective(img1, matrix, (w, h))
        return aligned_img, img2
