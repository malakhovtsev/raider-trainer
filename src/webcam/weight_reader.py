import re
import warnings

import easyocr

NUMBER = re.compile(r"\d+(?:\.\d+)?")
MAX_WEIGHT = 500

class OcrWeightReader:
    """A session WeightReader that reads the number on a weight (or a sign) with EasyOCR.

    Loading takes several seconds, so make one and reuse it. The first ever run downloads
    EasyOCR's models from the internet.
    """

    def __init__(self) -> None:
        with warnings.catch_warnings():
            # PyTorch prints deprecation and MPS warnings that mean nothing to the user
            warnings.simplefilter("ignore")
            self._reader = easyocr.Reader(["en"], gpu=False, verbose=False)

    def read_weight(self, frame) -> float | None:
        """The number in the frame read with the most confidence, or None if there's none.

        Reads all text and takes the number from it, so "25 KG" gives 25.
        """
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            detections = self._reader.readtext(frame)
        best = None
        for _, text, confidence in detections:
            match = NUMBER.search(text.replace(",", "."))
            if match and 0 < float(match.group()) <= MAX_WEIGHT:
                if best is None or confidence > best[1]:
                    best = (float(match.group()), confidence)
        if best is None:
            return None
        weight = best[0]
        return int(weight) if weight.is_integer() else weight
