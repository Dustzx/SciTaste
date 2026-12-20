"""Public geography, sample booths and walkable ground, shared by server and canvas."""

from functools import lru_cache

from taste_profile import DIMENSIONS
from taste_workflow import TasteError

# (name, x, y, door x, door y, roof)
LANDMARKS = [
    ("问题观星台", 4, 4, 4, 6, "#8188cf"),
    ("方法工坊", 3, 11, 5, 11, "#eb8053"),
    ("证据实验室", 11, 3, 11, 5, "#488ebd"),
    ("写作书屋", 3, 18, 5, 18, "#419f91"),
    ("视觉画廊", 18, 3, 18, 5, "#dc6990"),
    ("审稿议事厅", 10, 19, 12, 19, "#9064b2"),
    ("协作驿站", 19, 10, 19, 12, "#da9343"),
]
TREES = [
    (1, 4),
    (3, 1),
    (7, 0),
    (0, 7),
    (1, 9),
    (1, 14),
    (3, 15),
    (1, 20),
    (4, 21),
    (6, 20),
    (8, 22),
    (12, 21),
    (14, 22),
    (15, 1),
    (9, 1),
    (14, 3),
    (20, 1),
    (21, 5),
    (22, 8),
    (21, 13),
    (22, 15),
    (21, 17),
    (17, 21),
    (18, 8),
    (8, 17),
    (6, 6),
    (7, 14),
    (14, 7),
]
SAMPLES = [(13, 17), (16, 16), (17, 13)]
LAMPS = [
    (9, 9),
    (9, 13),
    (13, 9),
    (13, 13),
    (6, 17),
    (17, 6),
    (12, 7),
    (7, 12),
    (18, 14),
    (14, 18),
]
SIZE = 23


def tile(x, y):
    if x + y < 4 or x + y > 41 or abs(x - y) > 20:
        return " "
    if (x - 19) ** 2 + (y - 19) ** 2 < 8 or x == 19 and y >= 19:
        return "~"
    if (
        any(abs(x - i) < 2 and abs(y - j) < 2 for _, i, j, *_ in LANDMARKS)
        or (x, y) in TREES + LAMPS + SAMPLES
    ):
        return "#"
    if (
        abs(x - 11) + abs(y - 11) <= 3
        or x == 11
        and 4 <= y <= 16
        or y == 11
        and 4 <= x <= 16
        or y == 7
        and 4 <= x <= 18
        or x == 7
        and 4 <= y <= 18
        or x == 4
        and y == 6
        or y == 18
        and 4 <= x <= 7
        or x == 18
        and 4 <= y <= 7
        or x == 15
        and 7 <= y <= 14
        or y == 15
        and 7 <= x <= 14
        or y == 19
        and x in (12, 13, 14)
        or x == 19
        and y in (12, 13, 14)
        or y == 14
        and x >= 15
        and x <= 19
        or x == 14
        and y >= 15
        and y <= 19
    ):
        return "+"
    return "."


@lru_cache
def world():
    ground = ["".join(tile(x, y) for x in range(SIZE)) for y in range(SIZE)]
    spots = []
    for y in range(2, 21):
        for x in range(2, 21):
            if ground[y][x] != "." or abs(x - 11) + abs(y - 11) < 5:
                continue
            if any(abs(x - i) < 3 and abs(y - j) < 3 for _, i, j, *_ in LANDMARKS):
                continue
            if any(
                abs(x - i) < 2 and abs(y - j) < 2 for i, j in SAMPLES + TREES + LAMPS
            ):
                continue
            if any(abs(x - i) < 2 and abs(y - j) < 2 for i, j in spots):
                continue
            if not any(
                ground[y + b][x + a] in ".+"
                for a, b in [(1, 0), (0, 1), (-1, 0), (0, -1)]
            ):
                continue
            spots.append([x, y])
    return {
        "ground": ground,
        "trees": TREES,
        "lamps": LAMPS,
        "samples": SAMPLES,
        "spots": spots,
        "places": [
            {
                "name": n,
                "x": x,
                "y": y,
                "door": [a, b],
                "roof": color,
                "dimension": DIMENSIONS[i],
                "index": i,
            }
            for i, (n, x, y, a, b, color) in enumerate(LANDMARKS)
        ],
    }


def position(x, y):
    if (
        not all(type(a) is int and 0 <= a < SIZE for a in (x, y))
        or tile(x, y) not in ".+"
    ):
        raise TasteError(400, "请在岛上可行走区域落脚")
