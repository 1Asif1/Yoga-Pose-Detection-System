import numpy as np
from typing import List, Tuple

# Utilities for working with MediaPipe pose landmarks
# expects a sequence with .x and .y attributes (mediapipe.framework.formats.landmark_pb2.NormalizedLandmark)

IDX = {
    "NOSE": 0,
    "LEFT_SHOULDER": 11,
    "RIGHT_SHOULDER": 12,
    "LEFT_ELBOW": 13,
    "RIGHT_ELBOW": 14,
    "LEFT_WRIST": 15,
    "RIGHT_WRIST": 16,
    "LEFT_HIP": 23,
    "RIGHT_HIP": 24,
    "LEFT_KNEE": 25,
    "RIGHT_KNEE": 26,
    "LEFT_ANKLE": 27,
    "RIGHT_ANKLE": 28,
}


def lm_xy(landmarks, i: int) -> np.ndarray:
    lm = landmarks[i]
    return np.array([lm.x, lm.y], dtype=np.float32)


def angle(a: np.ndarray, b: np.ndarray, c: np.ndarray) -> float:
    """Return angle ABC in degrees for points a, b, c (2D)."""
    ba = a - b
    bc = c - b
    denom = (np.linalg.norm(ba) * np.linalg.norm(bc)) + 1e-6
    cosang = np.clip(np.dot(ba, bc) / denom, -1.0, 1.0)
    ang = np.degrees(np.arccos(cosang))
    return float(ang)


def dist(a: np.ndarray, b: np.ndarray) -> float:
    return float(np.linalg.norm(a - b))


def center(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    return (a + b) / 2.0


def clamp01(x: float) -> float:
    return float(max(0.0, min(1.0, x)))


def score_from_threshold(value: float, target: float, tol: float, hard_tol: float = None) -> float:
    """Soft scoring around a target. 1.0 when |value-target|<=tol; decays to 0 by hard_tol.
    If hard_tol is None, hard_tol = 3*tol.
    """
    if hard_tol is None:
        hard_tol = 3.0 * tol
    d = abs(value - target)
    if d <= tol:
        return 1.0
    if d >= hard_tol:
        return 0.0
    return clamp01(1.0 - (d - tol) / (hard_tol - tol))
