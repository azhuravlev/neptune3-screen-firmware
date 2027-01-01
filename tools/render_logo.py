"""Заставка boot и homing: решётка корпуса N3P голубым на чёрном.

Ортографическая проекция двоичного STL сверху (вдоль Z: решётка лежит
плашмя) с наклоном TILT. Грани голубые (#1E9BE8) с затенением по нормали,
верхний ярус (буквы N3P на ступице) высветлен по высоте, фон чёрный. Рисуется
в SUPERSAMPLE раз крупнее и усредняется — края букв чёткие. Картинка
вписывается в WIDTH×HEIGHT с полями и сохраняется как PNG без прозрачности
(экран TJC её не знает).

Запуск (из корня репозитория прошивки):
    uv run --with numpy --with matplotlib python -I tools/render_logo.py \
        tools/N3P_korpus_for_voolcano_fans-FrontGrill.stl src/images/284.png
"""

import struct
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.collections import PolyCollection
from PIL import Image  # зависимость matplotlib

WIDTH, HEIGHT = 200, 200  # px картинки на странице 272×480
TILT = 15  # градусов наклона решётки к зрителю
MARGIN = 8
BLUE = np.array([0x1E, 0x9B, 0xE8]) / 255
LIGHT = np.array([-0.35, 0.45, 1.0])  # свет сверху-слева, как на иконках
HIGHLIGHT = np.array([0.55, 0.75, 0.85])  # добавка к верхнему ярусу (буквам)
SUPERSAMPLE = 4


def read_stl(path: Path) -> np.ndarray:
    """Треугольники двоичного STL: массив (N, 3, 3)."""
    data = path.read_bytes()
    count = struct.unpack_from("<I", data, 80)[0]
    record = np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
    return np.frombuffer(data, dtype=record, count=count, offset=84)["v"].astype(float)


def render(triangles: np.ndarray, out: Path) -> None:
    # высота грани до наклона: верх букв N3P выше ступицы, но смотрит туда же,
    # поэтому различать их приходится по высоте, а не по нормали
    height = triangles[:, :, 2].mean(axis=1)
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
    height = height[keep]
    facing = normals[:, 2] > 0  # смотрим сверху: видны грани с нормалью к +Z
    triangles, normals, height = triangles[facing], normals[facing], height[facing]
    shade = np.clip(normals @ (LIGHT / np.linalg.norm(LIGHT)), 0, 1)
    rise = (height - height.min()) / (height.max() - height.min())
    # верхний ярус (буквы) почти белёсо-голубой, нижние темнее
    colors = np.clip(
        BLUE * (0.3 + 0.6 * shade[:, None]) + rise[:, None] ** 10 * HIGHLIGHT, 0, 1
    )
    order = np.argsort(triangles[:, :, 2].mean(axis=1))  # нижние первыми
    polys = triangles[order][:, :, :2]

    # рисуем в SUPERSAMPLE раз крупнее и усредняем блоки: края букв чётче
    fig = plt.figure(
        figsize=(WIDTH * SUPERSAMPLE / 100, HEIGHT * SUPERSAMPLE / 100), dpi=100
    )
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
    big = np.asarray(fig.canvas.buffer_rgba())[:, :, :3].astype(float)  # type: ignore[attr-defined]
    plt.close(fig)
    s = SUPERSAMPLE
    rgb = big.reshape(HEIGHT, s, WIDTH, s, 3).mean(axis=(1, 3)).round()
    # RGB без альфы: savefig пишет RGBA, а экрану альфа не нужна
    Image.fromarray(rgb.astype(np.uint8), "RGB").save(out)


def main() -> None:
    stl, out = Path(sys.argv[1]), Path(sys.argv[2])
    render(read_stl(stl), out)
    print(out)


if __name__ == "__main__":
    main()
