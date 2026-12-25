from line_follower.model import sensors, error, advance


def test_center():
    s = sensors(-0.15, 0, 0)
    assert max(s) == s[2]


def test_error():
    assert error([1, 0, 0, 0, 0]) == 2
    assert error([0, 0, 0, 0, 1]) == -2
    assert error([0]*5) is None
    assert error([]) is None


def test_motion():
    assert advance(0, 0, 0, 1, 0, 0.1) == (0.1, 0.0, 0.0)
