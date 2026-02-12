import math
import pygame

TRACK_POINTS = [
    (250, 120),
    (780, 120),
    (880, 200),
    (880, 420),
    (780, 500),
    (250, 500),
    (150, 420),
    (150, 200),
    (250, 120)
]

TRACK_WIDTH = 80 

START_X, START_Y = TRACK_POINTS[0]
START_ANGLE = 0.0 
START_LINE_HALF = 60  


def draw_track(surface):
    """Малює фон, трасу та лінію старт/фініш."""
    surface.fill((20, 120, 20))

    pygame.draw.lines(surface, (30, 30, 30), False, TRACK_POINTS, TRACK_WIDTH)

    pygame.draw.lines(surface, (255, 255, 255), False, TRACK_POINTS, 4)

    pygame.draw.line(
        surface,
        (255, 255, 255),
        (START_X - 20, START_Y),
        (START_X + 20, START_Y),
        4
    )


def _point_segment_distance(px, py, ax, ay, bx, by):
    """Мінімальна відстань від точки до відрізка."""
    vx, vy = bx - ax, by - ay
    wx, wy = px - ax, py - ay
    seg_len_sq = vx * vx + vy * vy

    if seg_len_sq == 0:
        return math.hypot(px - ax, py - ay)

    t = (wx * vx + wy * vy) / seg_len_sq
    t = max(0.0, min(1.0, t))
    proj_x = ax + t * vx
    proj_y = ay + t * vy
    return math.hypot(px - proj_x, py - proj_y)


def is_on_track(x, y, margin=4.0):
    """
    Повертає True, якщо точка (x, y) знаходиться на полотні траси.
    Використовує відстань до ламаної TRACK_POINTS.
    """
    min_dist = float("inf")
    for i in range(len(TRACK_POINTS) - 1):
        ax, ay = TRACK_POINTS[i]
        bx, by = TRACK_POINTS[i + 1]
        d = _point_segment_distance(x, y, ax, ay, bx, by)
        if d < min_dist:
            min_dist = d

    return min_dist <= (TRACK_WIDTH / 2.0 + margin)
