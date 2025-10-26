# tests/test_detection.py
import pytest
from app.detection import analyze_image_bytes
import cv2
import numpy as np

def test_analyze_blank_image():
    # create a blank image (no face) -> should detect False
    img = np.zeros((480,640,3), dtype=np.uint8)
    _, buf = cv2.imencode(".jpg", img)
    res = analyze_image_bytes(buf.tobytes())
    assert res["detected"] in (False, None)
