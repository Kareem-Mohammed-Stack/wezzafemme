from PIL import Image
from collections import deque
import os

SRC = r"C:\Users\zezos\OneDrive\Desktop\orca\Wezzafemme\_tmp_gql\cutouts"
OUT = r"C:\Users\zezos\OneDrive\Desktop\orca\Wezzafemme\assets"

NAMES = [
    "straightener",
    "necklace",
    "soursop",
    "petbed",
    "pillow",
    "blower",
    "nightlight",
    "kids-figurine",
]


def is_red(r, g, b):
    return r > 18 and g < 95 and b < 95 and r > g + 10 and r > b + 6


def is_wall(r, g, b):
    mn = min(r, g, b)
    mx = max(r, g, b)
    return mn >= 228 and (mx - mn) <= 24


def is_grey(r, g, b):
    mn = min(r, g, b)
    mx = max(r, g, b)
    return 130 <= mn <= 215 and (mx - mn) <= 42


def is_platform(r, g, b):
    mn = min(r, g, b)
    mx = max(r, g, b)
    return mn >= 188 and (mx - mn) <= 30


def flood(im, pred, seeds):
    w, h = im.size
    px = im.load()
    bg = bytearray(w * h)
    q = deque()

    def push(x, y):
        if x < 0 or y < 0 or x >= w or y >= h:
            return
        i = y * w + x
        if bg[i]:
            return
        r, g, b, a = px[x, y]
        if a == 0 or pred(r, g, b):
            bg[i] = 1
            q.append((x, y))

    for seed in seeds:
        push(*seed)

    while q:
        x, y = q.popleft()
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < w and 0 <= ny < h:
                i = ny * w + nx
                if bg[i]:
                    continue
                r, g, b, a = px[nx, ny]
                if a and pred(r, g, b):
                    bg[i] = 1
                    q.append((nx, ny))

    for y in range(h):
        for x in range(w):
            if bg[y * w + x]:
                px[x, y] = (0, 0, 0, 0)


def clean_fringe(im):
    w, h = im.size
    px = im.load()
    for _ in range(40):
        kill = []
        for y in range(h):
            for x in range(w):
                r, g, b, a = px[x, y]
                if a == 0:
                    continue
                if r > g + 18 and abs(g - b) < 28 and g < 140:
                    edge = False
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        if nx < 0 or ny < 0 or nx >= w or ny >= h or px[nx, ny][3] == 0:
                            edge = True
                            break
                    if edge:
                        kill.append((x, y))
        if not kill:
            break
        for x, y in kill:
            px[x, y] = (0, 0, 0, 0)


def keep_product_components(im, min_alpha=50):
    w, h = im.size
    px = im.load()
    seen = bytearray(w * h)
    components = []

    for y in range(h):
        for x in range(w):
            i = y * w + x
            if seen[i] or px[x, y][3] < min_alpha:
                continue
            comp = []
            q = deque([(x, y)])
            seen[i] = 1
            while q:
                cx, cy = q.popleft()
                comp.append((cx, cy))
                for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
                    if 0 <= nx < w and 0 <= ny < h:
                        j = ny * w + nx
                        if not seen[j] and px[nx, ny][3] >= min_alpha:
                            seen[j] = 1
                            q.append((nx, ny))

            xs = [p[0] for p in comp]
            ys = [p[1] for p in comp]
            cx = sum(xs) / len(comp)
            cy = sum(ys) / len(comp)
            bw = max(xs) - min(xs) + 1
            bh = max(ys) - min(ys) + 1
            components.append(
                {
                    "pixels": comp,
                    "area": len(comp),
                    "cx": cx,
                    "cy": cy,
                    "bw": bw,
                    "bh": bh,
                }
            )

    components.sort(key=lambda c: c["area"], reverse=True)
    keep = bytearray(w * h)

    def component_stats(comp):
        brightness_values = []
        for x, y in comp["pixels"]:
            r, g, b, a = px[x, y]
            if a:
                brightness_values.append((r + g + b) / 3)
        if not brightness_values:
            return 0.0, 0.0
        mean_brightness = sum(brightness_values) / len(brightness_values)
        variance = sum((value - mean_brightness) ** 2 for value in brightness_values) / len(
            brightness_values
        )
        return mean_brightness, variance

    def is_studio_panel(comp, mean_brightness, variance):
        if comp["bh"] < 70 and comp["bw"] > 0.45 * w:
            return True
        if mean_brightness > 215 and variance < 650:
            return True
        return False

    for comp in components:
        mean_brightness, variance = component_stats(comp)
        in_center = 0.12 * w <= comp["cx"] <= 0.88 * w
        tall_enough = comp["bh"] >= 80
        wide_enough = comp["bw"] >= 60
        large_enough = comp["area"] >= 2500

        if (
            in_center
            and tall_enough
            and wide_enough
            and large_enough
            and not is_studio_panel(comp, mean_brightness, variance)
        ):
            for x, y in comp["pixels"]:
                keep[y * w + x] = 1

    if not any(keep):
        for comp in components:
            mean_brightness, variance = component_stats(comp)
            if not is_studio_panel(comp, mean_brightness, variance):
                for x, y in comp["pixels"]:
                    keep[y * w + x] = 1
                break

    for y in range(h):
        for x in range(w):
            if not keep[y * w + x]:
                px[x, y] = (0, 0, 0, 0)


def trim(im, pad=12):
    bbox = im.getbbox()
    if not bbox:
        return im
    l, t, r, b = bbox
    w, h = im.size
    l = max(0, l - pad)
    t = max(0, t - pad)
    r = min(w, r + pad)
    b = min(h, b + pad)
    return im.crop((l, t, r, b))


def upscale(im, target=1200):
    w, h = im.size
    longest = max(w, h)
    if longest >= target:
        return im
    scale = target / longest
    return im.resize((int(w * scale), int(h * scale)), Image.Resampling.LANCZOS)


def keep_wood_components(im, min_alpha=50):
    w, h = im.size
    px = im.load()
    seen = bytearray(w * h)
    keep = bytearray(w * h)

    for y in range(h):
        for x in range(w):
            i = y * w + x
            if seen[i] or px[x, y][3] < min_alpha:
                continue
            comp = []
            q = deque([(x, y)])
            seen[i] = 1
            while q:
                cx, cy = q.popleft()
                comp.append((cx, cy))
                for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
                    if 0 <= nx < w and 0 <= ny < h:
                        j = ny * w + nx
                        if not seen[j] and px[nx, ny][3] >= min_alpha:
                            seen[j] = 1
                            q.append((nx, ny))

            brightness_values = []
            for cx, cy in comp:
                r, g, b, a = px[cx, cy]
                if a:
                    brightness_values.append((r + g + b) / 3)

            if not brightness_values:
                continue

            mean_brightness = sum(brightness_values) / len(brightness_values)
            xs = [p[0] for p in comp]
            ys = [p[1] for p in comp]
            cx = sum(xs) / len(comp)
            bw = max(xs) - min(xs) + 1
            bh = max(ys) - min(ys) + 1

            if (
                0.1 * w <= cx <= 0.9 * w
                and 65 <= mean_brightness <= 195
                and bw >= 35
                and bh >= 70
                and len(comp) >= 700
            ):
                for cx, cy in comp:
                    keep[cy * w + cx] = 1

    for y in range(h):
        for x in range(w):
            if not keep[y * w + x]:
                px[x, y] = (0, 0, 0, 0)


def keep_largest(im, min_alpha=50):
    w, h = im.size
    px = im.load()
    seen = bytearray(w * h)
    best = []

    for y in range(h):
        for x in range(w):
            i = y * w + x
            if seen[i] or px[x, y][3] < min_alpha:
                continue
            comp = []
            q = deque([(x, y)])
            seen[i] = 1
            while q:
                cx, cy = q.popleft()
                comp.append((cx, cy))
                for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
                    if 0 <= nx < w and 0 <= ny < h:
                        j = ny * w + nx
                        if not seen[j] and px[nx, ny][3] >= min_alpha:
                            seen[j] = 1
                            q.append((nx, ny))
            if len(comp) > len(best):
                best = comp

    mask = bytearray(w * h)
    for x, y in best:
        mask[y * w + x] = 1

    for y in range(h):
        for x in range(w):
            if not mask[y * w + x]:
                px[x, y] = (0, 0, 0, 0)


def process(name):
    path = os.path.join(SRC, name + ".jpg")
    im = Image.open(path).convert("RGBA")

    if name == "kids-figurine":
        w, h = im.size
        im = im.crop((int(w * 0.22), int(h * 0.08), int(w * 0.78), int(h * 0.92)))

    w, h = im.size
    px = im.load()

    edge = (
        [(x, 0) for x in range(w)]
        + [(x, h - 1) for x in range(w)]
        + [(0, y) for y in range(h)]
        + [(w - 1, y) for y in range(h)]
    )
    side = [(0, y) for y in range(h)] + [(w - 1, y) for y in range(h)]

    flood(im, is_red, edge)
    if name != "kids-figurine":
        flood(im, is_wall, edge)
        flood(im, is_grey, side)

    if name != "kids-figurine":
        seeds = []
        for y in range(int(h * 0.72), h, 8):
            for x in range(0, w, 16):
                r, g, b, a = px[x, y]
                if a and is_platform(r, g, b):
                    seeds.append((x, y))
                    break
        flood(im, is_platform, seeds)

    if name != "kids-figurine":
        clean_fringe(im)
    if name == "kids-figurine":
        keep_wood_components(im)
    else:
        keep_product_components(im)
    im = trim(im)
    im = upscale(im)

    dest = os.path.join(OUT, "orca-cutout-" + name + ".png")
    im.save(dest, optimize=True)
    print(name, im.size)


if __name__ == "__main__":
    for item in NAMES:
        process(item)
