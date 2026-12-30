import numpy as np

from modules.video_editor import text_lift

CAP, MARGIN, H = 92, 440, 1920


def _frame():
    return np.full((270, 480), 180.0, np.float32)


def test_floor_line_does_not_switch_captions_off():
    f = _frame()
    f[200:, :] = 110.0                                  # a floor line inside the caption band
    assert text_lift(f, CAP, MARGIN, H) == 0


def test_drawn_writing_in_the_band_is_detected():
    f = _frame()
    for x in range(140, 340, 8):                        # letters: many side edges
        f[198:206, x:x + 4] = 20.0
    assert text_lift(f, CAP, MARGIN, H) > 0
