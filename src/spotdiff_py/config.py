class Config:
    """Configuration class for spot difference parameters."""
    DEFAULT_GAUSSIAN_KSIZE = (5, 5)
    DEFAULT_DIFF_THRESHOLD = 35
    DEFAULT_MIN_CONTOUR_AREA = 100

    def __init__(
        self,
        gaussian_ksize: tuple[int, int]=DEFAULT_GAUSSIAN_KSIZE,
        diff_threshold: int=DEFAULT_DIFF_THRESHOLD,
        min_contour_area: int=DEFAULT_MIN_CONTOUR_AREA,
    ):
        """Initializes the configuration with default or provided values."""
        self.gaussian_ksize = gaussian_ksize
        self.diff_threshold = diff_threshold
        self.min_contour_area = min_contour_area

    def update(self, **kwargs):
        """Updates configuration attributes with provided keyword arguments."""
        for key, value in kwargs.items():
            if hasattr(self, key):
                setattr(self, key, value)

    def to_dict(self):
        """Returns the configuration as a dictionary."""
        return {
            "gaussian_ksize": self.gaussian_ksize,
            "diff_threshold": self.diff_threshold,
            "min_contour_area": self.min_contour_area,
        }
