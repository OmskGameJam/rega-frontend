"""Run python asset-src/build_winter.py to reconstruct the map (Pillow + NumPy).
Use --render to export the edited Tiled map without reconstructing it.
"""
import argparse
from pathlib import Path
import xml.etree.ElementTree as ET

import numpy as np
from PIL import Image

ASSETS = Path(__file__).resolve().parent
PUBLIC = ASSETS.parent / "public"
OUT = ASSETS / "winter"
MAP = OUT / "winter.tmx"
SIZE = 16


def tiles(name):
    pixels = np.asarray(Image.open(ASSETS / name).convert("RGBA"))
    return pixels.reshape(-1, SIZE, 40, SIZE, 4).transpose(0, 2, 1, 3, 4).reshape(-1, SIZE, SIZE, 4)


def read_layers(root):
    return np.array([[int(v) for v in layer.text.split(",")]
                     for layer in root.findall("layer/data")]).T


def reconstruct():
    root = ET.parse(ASSETS / "безымянный.tmx").getroot()
    ref = Image.open(PUBLIC / "the-big-one.png")
    palette = np.array(ref.getpalette()[:48], dtype=int).reshape(16, 3)
    w, h = ref.width // 4, ref.height // 4
    reference = np.asarray(ref).reshape(h, 4, w, 4).transpose(0, 2, 1, 3).reshape(-1, 16)
    summer = np.asarray(Image.open(PUBLIC / "summer.png").convert("RGB"))
    summer = summer.reshape(-1, SIZE, 80, SIZE, 3).transpose(0, 2, 1, 3, 4).reshape(-1, SIZE, SIZE, 3)

    # Sampling phase (3, 3) recovered by build_halloface.py. Prefer real layer stacks.
    lookup = {}
    def add(rgb, stack):
        sample = rgb[3::4, 3::4, :3].reshape(16, 1, 3)
        key = ((sample - palette) ** 2).sum(axis=2).argmin(axis=1)
        lookup.setdefault(tuple(key), stack)

    original = read_layers(root)
    for rgb, stack in zip(summer, original):
        add(rgb, stack)
    sakura = tiles("Overworld-sakura.png")
    for gid, tile in enumerate(sakura, 1):
        if not tile[:, :, 3].any():
            continue
        for base in (284, 162, 1):
            if tile[:, :, 3].min() == 255:
                add(tile, [gid, 0, 0, 0, 0])
                break
            add(np.where(tile[:, :, 3:] > 0, tile, sakura[base - 1]), [base, gid, 0, 0, 0])

    keys = np.array(list(lookup))
    distances = ((palette[:, None] - palette) ** 2).sum(axis=2)
    patterns, inverse, counts = np.unique(reference, axis=0, return_inverse=True, return_counts=True)
    matches = []
    approximate = 0
    for pattern, count in zip(patterns, counts):
        key = tuple(pattern)
        if key not in lookup:
            approximate += count
            key = tuple(keys[distances[pattern, keys].sum(axis=1).argmin()])
        matches.append(lookup[key])
    print(f"{len(reference) - approximate}/{len(reference)} exact thumbnail matches")
    layers = np.array(matches)[inverse.ravel()].reshape(h, w, -1)

    # The 4px samples confuse individual stone, gate and water tiles.
    # Reuse the intact front wall and tower from the small map on both sides.
    source = original.reshape(50, 80, -1)
    castle = layers[38:58, 183:197]
    castle[:] = 0
    castle[:, :, 0] = 406
    castle[:3, :, 0] = 284
    castle[3:10, 3:11, 1:3] = source[4:11, 75:76, 1:3]
    castle[10:13, 3:11, 1] = 741
    castle[13:, 3:8] = source[4:11, 75:80]
    castle[13:, 8:11] = source[4:11, 75:78]
    castle[13:, 8:11, 3:] = 0
    for x in (0, 11):
        castle[:9, x:x+3, 2] = source[:9, 72:75, 2]
        castle[9:, x:x+3, 2] = source[:11, 72:75, 2]

    ts = ET.parse(ASSETS / "Overworld.tsx")
    ts.getroot().set("name", "Overworld-winter")
    ts.find("image").set("source", "../Overworld-winter.png")
    ts.write(OUT / "winter.tsx", encoding="utf-8", xml_declaration=True)
    root.find("tileset").set("source", "winter.tsx")
    for node in [root, *root.findall("layer")]:
        node.attrib.update(width=str(w), height=str(h))
    for index, data in enumerate(root.findall("layer/data")):
        data.text = "\n" + ",\n".join(",".join(map(str, row)) for row in layers[:, :, index]) + "\n"
    ET.ElementTree(root).write(MAP, encoding="utf-8", xml_declaration=True)


def render():
    root = ET.parse(MAP).getroot()
    w, h = int(root.get("width")), int(root.get("height"))
    sheet = tiles("Overworld-winter.png")
    stacks, inverse = np.unique(read_layers(root), axis=0, return_inverse=True)
    rendered = []
    for stack in stacks:
        tile = Image.new("RGBA", (SIZE, SIZE))
        for gid in stack:
            if gid:
                tile.alpha_composite(Image.fromarray(sheet[gid - 1]))
        rendered.append(np.asarray(tile))
    pixels = np.array(rendered)[inverse.ravel()].reshape(h, w, SIZE, SIZE, 4)
    pixels = pixels.transpose(0, 2, 1, 3, 4).reshape(h * SIZE, w * SIZE, 4)
    assert pixels[:, :, 3].min() == 255
    full = Image.fromarray(pixels[:, :, :3])
    full.save(OUT / "winter.png")
    small = full.resize((w * 4, h * 4), Image.Resampling.NEAREST)
    small.save(PUBLIC / "winter-extended.png", optimize=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--render", action="store_true")
    OUT.mkdir(exist_ok=True)
    if not parser.parse_args().render:
        reconstruct()
    render()
