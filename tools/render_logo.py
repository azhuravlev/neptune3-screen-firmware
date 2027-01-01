"""Заставка boot и homing: решётка корпуса N3P голубым на чёрном.

Ортографическая проекция двоичного STL сверху (вдоль Z: решётка лежит
плашмя), грани залиты цветом
синего стиля n3s (#1E9BE8) с затенением по нормали, фон чёрный. Картинка
вписывается в WIDTH×HEIGHT с полями и сохраняется как PNG без прозрачности
(экран TJC её не знает).

Запуск (из корня репозитория прошивки):
    uv run --with numpy --with matplotlib python -I tools/render_logo.py \
        tools/N3P_korpus_for_voolcano_fans-FrontGrill.stl src/images/284.png
"""

import struct
import sys
import zlib
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.collections import PolyCollection

WIDTH, HEIGHT = 200, 200  # px картинки на странице 272×480
TILT = 15  # градусов наклона решётки к зрителю
MARGIN = 8
BLUE = np.array([0x1E, 0x9B, 0xE8]) / 255
LIGHT = np.array([-0.35, 0.45, 1.0])  # свет сверху-слева, как на иконках


def read_stl(path: Path) -> np.ndarray:
    """Треугольники двоичного STL: массив (N, 3, 3)."""
    data = path.read_bytes()
    count = struct.unpack_from("<I", data, 80)[0]
    record = np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
    return np.frombuffer(data, dtype=record, count=count, offset=84)["v"].astype(float)


def render(triangles: np.ndarray, out: Path) -> None:
    # наклон к зрителю: боковые грани рельефа дают объём
    t = np.radians(TILT)
    rotate = np.array([[1, 0, 0], [0, np.cos(t), -np.sin(t)], [0, np.sin(t), np.cos(t)]])
    triangles = triangles @ rotate.T
    normals = np.cross(
        triangles[:, 1] - triangles[:, 0], triangles[:, 2] - triangles[:, 0]
    )
    length = np.linalg.norm(normals, axis=1)
    keep = length > 0
    triangles, normals = triangles[keep], normals[keep] / length[keep, None]
    facing = normals[:, 2] > 0  # смотрим сверху: видны грани с нормалью к +Z
    triangles, normals = triangles[facing], normals[facing]
    shade = np.clip(normals @ (LIGHT / np.linalg.norm(LIGHT)), 0, 1)
    colors = BLUE * (0.35 + 0.65 * shade[:, None])
    order = np.argsort(triangles[:, :, 2].mean(axis=1))  # нижние первыми
    polys = triangles[order][:, :, :2]

    fig = plt.figure(figsize=(WIDTH / 100, HEIGHT / 100), dpi=100)
    ax = fig.add_axes((0, 0, 1, 1))
    ax.set_facecolor("black")
    fig.patch.set_facecolor("black")
    ax.add_collection(
        PolyCollection(list(polys), facecolors=colors[order], edgecolors="none")
    )
    lo, hi = polys.reshape(-1, 2).min(axis=0), polys.reshape(-1, 2).max(axis=0)
    scale = min(
        (WIDTH - 2 * MARGIN) / (hi[0] - lo[0]), (HEIGHT - 2 * MARGIN) / (hi[1] - lo[1])
    )
    cx, cy = (lo + hi) / 2
    ax.set_xlim(cx - WIDTH / 2 / scale, cx + WIDTH / 2 / scale)
    ax.set_ylim(cy - HEIGHT / 2 / scale, cy + HEIGHT / 2 / scale)
    ax.axis("off")
    fig.canvas.draw()
    rgb = np.asarray(fig.canvas.buffer_rgba())[:, :, :3]  # type: ignore[attr-defined]
    plt.close(fig)
    out.write_bytes(png_rgb(rgb))


def png_rgb(rgb: np.ndarray) -> bytes:
    """PNG RGB 8 бит без альфы: savefig пишет RGBA, а экрану альфа не нужна."""
    h, w, _ = rgb.shape

    def chunk(kind: bytes, body: bytes) -> bytes:
        crc = zlib.crc32(kind + body)
        return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", crc)

    raw = b"".join(b"\x00" + rgb[y].astype(np.uint8).tobytes() for y in range(h))
    head = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", head)
        + chunk(b"IDAT", zlib.compress(raw, 9))
        + chunk(b"IEND", b"")
    )


def main() -> None:
    stl, out = Path(sys.argv[1]), Path(sys.argv[2])
    render(read_stl(stl), out)
    print(out)


if __name__ == "__main__":
    main()
