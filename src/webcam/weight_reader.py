import re
import warnings
from dataclasses import dataclass

import cv2
import easyocr

NUMBER = re.compile(r"\d+(?:\.\d+)?")
MAX_WEIGHT = 500
OCR_WIDTH = 640  # frames are shrunk to this width before reading: much faster, still sharp enough

@dataclass(frozen=True)
class TextReading:
    """One piece of text found in a frame.

    Attributes:
        box: Corner points around the text, in frame pixels.
        text: The text as read.
        weight: The number in the text if it's a plausible weight, else None.
        confidence: How sure the reader is, 0 to 1.
    """
    box: list[tuple[int, int]]
    text: str
    weight: float | None
    confidence: float

class OcrWeightReader:
    """A session WeightReader that reads the number on a weight (or a sign) with EasyOCR.

    Loading takes several seconds, so make one and reuse it. The first ever run downloads
    EasyOCR's models. Reading takes a fraction of a second, too slow for every camera frame,
    so a GUI should read in the background (see terminal/webcam_set.py).
    """

    def __init__(self) -> None:
        with warnings.catch_warnings():
            # PyTorch prints deprecation and MPS warnings that mean nothing to the user
            warnings.simplefilter("ignore")
            self._reader = easyocr.Reader(["en"], gpu=False, verbose=False)

    def read_text(self, frame) -> list[TextReading]:
        """All text in the frame with its box, e.g. to draw boxes around it."""
        scale = min(1.0, OCR_WIDTH / frame.shape[1])
        small = cv2.resize(frame, None, fx=scale, fy=scale) if scale < 1 else frame
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            detections = self._reader.readtext(small)
        return [
            TextReading(
                box=[(int(x / scale), int(y / scale)) for x, y in box],
                text=text,
                weight=_weight_in(text),
                confidence=float(confidence),
            )
            for box, text, confidence in detections
        ]

    def read_weight(self, frame) -> float | None:
        """The weight read with the most confidence, or None if there's none.

        Reads all text and takes the number from it, so "25 KG" gives 25.
        """
        weights = [r for r in self.read_text(frame) if r.weight is not None]
        return max(weights, key=lambda r: r.confidence).weight if weights else None

def _weight_in(text: str) -> float | None:
    match = NUMBER.search(text.replace(",", "."))
    if not match or not 0 < float(match.group()) <= MAX_WEIGHT:
        return None
    weight = float(match.group())
    return int(weight) if weight.is_integer() else weight
