"""The live drawings in mystery.md: python3 mystery.py title|victim|weapon|clear|finale"""
import math, random, sys, time

COLS, ROWS = 62, 18
SUB = 8  # Every cell has 8 rows of blood in it, so drips move smoothly.
H = ROWS * SUB
PX = SUB // 2  # A letter's pixel is half a cell high, which makes it square.

BACK, BONE, DIM = (18, 6, 8), (240, 232, 228), (58, 22, 28)
TIP, BODY, SHADE = (224, 22, 40), (150, 8, 22), (96, 2, 14)

FONT = {k: v.split("/") for k, v in {
    "A": ".###./#...#/#...#/#####/#...#/#...#/#...#", "B": "####./#...#/#...#/####./#...#/#...#/####.",
    "C": ".###./#...#/#..../#..../#..../#...#/.###.", "D": "####./#...#/#...#/#...#/#...#/#...#/####.",
    "E": "#####/#..../#..../####./#..../#..../#####", "H": "#...#/#...#/#...#/#####/#...#/#...#/#...#",
    "I": "#####/..#../..#../..#../..#../..#../#####", "K": "#...#/#..#./#.#../##.../#.#../#..#./#...#",
    "L": "#..../#..../#..../#..../#..../#..../#####", "N": "#...#/##..#/#.#.#/#.#.#/#..##/#...#/#...#",
    "O": ".###./#...#/#...#/#...#/#...#/#...#/.###.", "P": "####./#...#/#...#/####./#..../#..../#....",
    "R": "####./#...#/#...#/####./#.#../#..#./#...#", "S": ".####/#..../#..../.###./....#/....#/####.",
    "T": "#####/..#../..#../..#../..#../..#../..#..", "U": "#...#/#...#/#...#/#...#/#...#/#...#/.###.", "W": "#...#/#...#/#...#/#.#.#/#.#.#/##.##/#...#",
    "?": ".###./#...#/....#/...#./..#../...../..#..", "!": "..#../..#../..#../..#../..#../...../..#..",
    " ": "...../...../...../...../...../...../.....",
    "0": ".###./#...#/#..##/#.#.#/##..#/#...#/.###.", "1": "..#../.##../..#../..#../..#../..#../.###.",
    "2": ".###./#...#/....#/...#./..#../.#.../#####", "3": "####./....#/....#/.###./....#/....#/####.",
    "4": "...#./..##./.#.#./#..#./#####/...#./...#.", "5": "#####/#..../####./....#/....#/#...#/.###.",
    "6": ".###./#..../#..../####./#...#/#...#/.###.", "7": "#####/....#/...#./..#../.#.../.#.../.#...",
    "8": ".###./#...#/#...#/.###./#...#/#...#/.###.", "9": ".###./#...#/#...#/.####/....#/....#/.###.",
}.items()}


def mix(a, b, p):
    p = min(1, max(0, p))
    return tuple(round(x + (y - x) * p) for x, y in zip(a, b))


def letters(text, top):
    """The cells of big letters in the middle of the screen, as {(column, pixel row)}."""
    left = (COLS - (len(text) * 6 - 1)) // 2
    return {(left + i * 6 + x, top + y) for i, c in enumerate(text) for y, row in enumerate(FONT[c]) for x, p in enumerate(row) if p == "#"}


class Canvas:
    def __init__(self):
        self.rows = [[BACK] * COLS for _ in range(H)]
        self.words = {}

    def dot(self, x, y, color):
        if 0 <= x < COLS:
            for s in range(max(0, y * PX), min(H, (y + 1) * PX)):
                self.rows[s][x] = color

    def run(self, x, top, bottom, color):
        """Blood in one column, brighter near its end."""
        if 0 <= x < COLS:
            for s in range(max(0, int(top)), min(H, int(bottom))):
                self.rows[s][x] = mix(TIP, color, (bottom - s) / 30)

    def say(self, row, text, color=BONE):
        left = (COLS - len(text)) // 2
        self.words.update({(left + i, row): (c, color) for i, c in enumerate(text) if c != " "})

    def show(self):
        out = ["\x1b[H"]
        for r in range(ROWS):
            now = None
            out.append(f"\x1b[{r + 1};1H")
            for x in range(COLS):
                cell = [self.rows[r * SUB + s][x] for s in range(SUB)]
                top, low = cell[0], cell[-1]
                if (x, r) in self.words:
                    char, low = self.words[x, r]
                elif max(abs(a - b) for a, b in zip(top, low)) < 40:
                    char, top = " ", cell[SUB // 2]
                    low = top
                else:
                    # One edge fits in a cell: where the colour is nearer to the lower one.
                    far = lambda a, b: sum(abs(p - q) for p, q in zip(a, b))
                    split = next(s for s in range(SUB) if far(cell[s], low) < far(cell[s], top))
                    char = chr(0x2588 - split)
                if (top, low) != now:
                    out.append("\x1b[1;38;2;%d;%d;%d;48;2;%d;%d;%dm" % (*low, *top))
                    now = top, low
                out.append(char)
        sys.stdout.write("".join(out))
        sys.stdout.flush()


class Drips:
    """Blood that gathers under letters, runs down, and lets drops go."""

    def __init__(self, shape, start, count, seed, floor=H):
        rng = random.Random(seed)
        lowest = {}
        for x, y in shape:
            lowest[x] = max(y, lowest.get(x, 0))
        # Only from the feet of the letters, so that they stay easy to read.
        feet = sorted(x for x in lowest if lowest[x] == max(lowest.values()))
        self.floor = floor
        self.all = [(x, (lowest[x] + 1) * PX, start + rng.random() * 1.1, 14 + rng.random() * 46, rng.random())
                    for x in rng.sample(feet, min(count, len(feet)))]

    def draw(self, c, t):
        for x, y, begin, long, kind in self.all:
            age = t - begin
            if age <= 0:
                continue
            end = min(y + long * (1 - math.exp(-age * 1.3)), self.floor)
            c.run(x, y, end, mix(SHADE, BODY, kind + 0.3))
            fall = (age - 0.9 - kind) % 1.7 if age > 0.9 + kind else -1
            if fall >= 0:
                at = end + 130 * fall * fall
                if at + 5 < self.floor:
                    c.run(x, at, at + 5, TIP)


def title(t):
    c = Canvas()
    shape = letters("WHO KILLED", 5) | letters("THIS TALK?", 15)
    for x, y in shape:
        # Blood soaks down through the letters, at a different speed in each column.
        soaked = (t - 0.7) * 17 - 5 * math.sin(x * 1.7) - 3 * math.sin(x * 0.6)
        c.dot(x, y, mix(BONE, mix(TIP, BODY, (soaked - y) / 9), (soaked - y) / 1.5))
    LOW.draw(c, t)
    return c


LOW = Drips(letters("THIS TALK?", 15), 1.5, 22, 7)


def beat(p, size):
    """A heartbeat, p columns after it starts, in pixels up."""
    points = [(0, 0), (1, 1), (2, 0), (3, -1), (4, 10), (5, -4), (6, 0), (8, 2), (10, 0)]
    for (a, h), (b, k) in zip(points, points[1:]):
        if a <= p < b:
            return size * (h + (k - h) * (p - a) / (b - a))
    return 0


def heart(c, t, beats, middle, color):
    """A monitor whose light goes round, 30 columns a second."""
    head = int(t * 30)
    for x in range(COLS):
        at = head - (head - x) % COLS
        if at < 0 or head - at > COLS - 6:
            continue
        height = lambda p: round(sum(beat(p - b, size) for b, size in beats if 0 <= p - b < 10))
        now, before = middle - height(at), middle - height(at - 1)
        glow = mix(color, DIM, (head - at) / COLS)
        for y in range(min(now, before), max(now, before) + 1):
            c.dot(x, y, BONE if head - at < 2 else glow)


def victim(t):
    c = Canvas()
    dead = t > 1.75
    slide = min(47, 1 + int(46 * min(1, t / 1.75) ** 1.4))
    for x, y in letters(f"SLIDE {slide:02}", 4):
        c.dot(x, y, TIP if dead else BONE)
    heart(c, t, [(4, 1), (19, 0.8), (33, 0.45), (44, 0.15)], 24, TIP)
    if t > 2.1:
        c.say(16, "Time of death: slide 47 of 94")
    return c


SHOTS = [(0.9, 9, 11), (1.2, 53, 8), (1.5, 50, 24)]


def weapon(t):
    c = Canvas()
    c.say(1, "The murder weapon:")
    for x, y in letters("BULLET", 6) | letters("POINTS", 16):
        c.dot(x, y, BONE)
    for when, x, y in SHOTS:
        age = t - when
        if age < 0:
            continue
        # A splash with an uneven edge, drops thrown out of it, and blood that runs down from it.
        size = 4.2 * min(1, age / 0.1)
        for dx in range(-6, 7):
            for dy in range(-6, 7):
                turn = math.atan2(dy, dx)
                edge = size * (0.8 + 0.3 * math.sin(turn * 5 + x) + 0.15 * math.sin(turn * 9 + y))
                far = math.hypot(dx, dy)
                if far <= edge:
                    c.dot(x + dx, y + dy, BACK if far < 0.8 else mix(BODY, TIP, far / 4))
        for i in range(9):
            turn, speed = i * 0.7 + x, 9 + (i * 37 + y) % 13
            out = speed * (1 - math.exp(-age * 7))
            c.dot(round(x + math.cos(turn) * out), round(y + math.sin(turn) * out * 0.8 + 3 * min(age, 0.6)), mix(TIP, BODY, age))
        for dx, long in ((-2, 30), (0, 52), (1, 20)):
            c.run(x + dx, (y + 2) * PX, (y + 2) * PX + long * (1 - math.exp(-age * 1.2)), BODY)
        if age < 0.07:
            c.rows = [[mix(p, BONE, 0.45) for p in row] for row in c.rows]
    if t > 1.9:
        c.say(16, "Fired at close range.")
    return c


def clear(t):
    c = Canvas()
    shock = t - 1.0
    for x, y in letters("CLEAR!", 4):
        c.dot(x, y, BONE if shock < 0 else mix(BONE, TIP, shock / 0.5))
    heart(c, t, [(31, 1.15)] + [(46 + 15 * i, 1) for i in range(12)], 24, TIP)
    if 0 <= shock < 0.16:
        # The shock: everything flashes.
        flash = mix(BONE, BACK, shock / 0.2)
        c.rows = [[flash if p == BACK else BACK for p in row] for row in c.rows]
    if t > 1.5:
        c.say(16, "This slide is running real code. Live.")
    return c


NAME = letters("BLOODPOINT", 5)
SPILL = Drips(NAME, 1.9, 24, 3, 12 * SUB - 2)


def finale(t):
    c = Canvas()
    # The letters are glass, and fill up with blood.
    for x, y in NAME:
        surface = 12.6 - 8.2 * min(1, max(0, t - 0.2) / 1.6) + 0.9 * math.sin(x * 0.45 + t * 7) * max(0, 1 - t / 2.4)
        blood = mix(TIP, BODY, (y - surface) / 9 + 0.12 * math.sin(x * 0.3 - t * 3))
        c.dot(x, y, blood if y >= surface else DIM)
    SPILL.draw(c, t)
    if t > 1.2:
        c.say(13, "Slides in your terminal. With a pulse.")
    if t > 1.7:
        c.say(15, "github.com/adamthewilliam/bloodpoint", (255, 92, 104))
    return c


scene = {"title": title, "victim": victim, "weapon": weapon, "clear": clear, "finale": finale}[sys.argv[1]]
sys.stdout.write("\x1b[?25l")
began = time.time()
while (now := time.time() - began) < 20:
    scene(now).show()
    time.sleep(max(0, 1 / 30 - (time.time() - began - now)))
