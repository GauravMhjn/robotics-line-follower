import math


def clamp(v, lo, hi):
    return max(lo, min(hi, v))


def track_y(x):
    return 0.6 * math.sin(0.8 * x)


def sensors(x, y, heading):
    values = []
    for offset in (0.10, 0.05, 0.0, -0.05, -0.10):
        sx = x + 0.15 * math.cos(heading) - offset * math.sin(heading)
        sy = y + 0.15 * math.sin(heading) + offset * math.cos(heading)
        values.append(math.exp(-0.5 * ((sy - track_y(sx)) / 0.035) ** 2))
    return values


def error(values):
    total = sum(values)
    if len(values) != 5 or total < 0.15:
        return None
    return sum(v*w for v, w in zip(values, (2, 1, 0, -1, -2))) / total


def advance(x, y, heading, speed, turn, dt):
    return (x + speed * math.cos(heading) * dt,
            y + speed * math.sin(heading) * dt,
            math.atan2(math.sin(heading + turn*dt), math.cos(heading + turn*dt)))
