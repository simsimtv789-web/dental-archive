from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter


ROOT = Path(__file__).resolve().parents[1]
ASSET_DIR = ROOT / "assets"
PNG_PATH = ASSET_DIR / "app_icon.png"
ICO_PATH = ASSET_DIR / "app_icon.ico"


def cubic_point(
    p0: tuple[float, float],
    p1: tuple[float, float],
    p2: tuple[float, float],
    p3: tuple[float, float],
    t: float,
) -> tuple[float, float]:
    mt = 1.0 - t
    x = mt**3 * p0[0] + 3 * mt**2 * t * p1[0] + 3 * mt * t**2 * p2[0] + t**3 * p3[0]
    y = mt**3 * p0[1] + 3 * mt**2 * t * p1[1] + 3 * mt * t**2 * p2[1] + t**3 * p3[1]
    return x, y


def cubic_points(
    p0: tuple[float, float],
    p1: tuple[float, float],
    p2: tuple[float, float],
    p3: tuple[float, float],
    steps: int = 34,
) -> list[tuple[float, float]]:
    return [cubic_point(p0, p1, p2, p3, index / steps) for index in range(1, steps + 1)]


def make_tooth_shape(scale: int) -> list[tuple[float, float]]:
    points: list[tuple[float, float]] = []
    segments = [
        ((512, 210), (434, 146), (326, 168), (280, 275)),
        ((280, 275), (226, 398), (280, 516), (326, 620)),
        ((326, 620), (366, 710), (376, 872), (444, 884)),
        ((444, 884), (493, 892), (490, 708), (512, 688)),
        ((512, 688), (534, 708), (531, 892), (580, 884)),
        ((580, 884), (648, 872), (658, 710), (698, 620)),
        ((698, 620), (744, 516), (798, 398), (744, 275)),
        ((744, 275), (698, 168), (590, 146), (512, 210)),
    ]
    points.append((512 / 1024 * scale, 210 / 1024 * scale))
    for segment in segments:
        points.extend(
            (x / 1024 * scale, y / 1024 * scale)
            for x, y in cubic_points(*segment)
        )
    return points


def draw_icon(size: int = 1024) -> Image.Image:
    image = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)

    # Soft blue vertical gradient background clipped by a rounded square mask.
    gradient = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    gradient_pixels = gradient.load()
    top = (42, 133, 255)
    bottom = (12, 56, 132)
    for y in range(size):
        ratio = y / max(1, size - 1)
        color = tuple(int(top[i] * (1 - ratio) + bottom[i] * ratio) for i in range(3))
        for x in range(size):
            gradient_pixels[x, y] = (*color, 255)

    mask = Image.new("L", (size, size), 0)
    mask_draw = ImageDraw.Draw(mask)
    margin = int(size * 0.07)
    radius = int(size * 0.23)
    mask_draw.rounded_rectangle(
        (margin, margin, size - margin, size - margin),
        radius=radius,
        fill=255,
    )
    image.alpha_composite(Image.composite(gradient, Image.new("RGBA", (size, size), (0, 0, 0, 0)), mask))

    # A subtle glassy highlight keeps the icon modern without becoming busy.
    highlight = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    highlight_draw = ImageDraw.Draw(highlight)
    highlight_draw.ellipse(
        (
            int(size * -0.16),
            int(size * -0.22),
            int(size * 0.92),
            int(size * 0.52),
        ),
        fill=(255, 255, 255, 38),
    )
    image.alpha_composite(Image.composite(highlight, Image.new("RGBA", (size, size), (0, 0, 0, 0)), mask))

    tooth_points = make_tooth_shape(size)

    shadow = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    shadow_draw = ImageDraw.Draw(shadow)
    shifted_points = [(x + size * 0.018, y + size * 0.028) for x, y in tooth_points]
    shadow_draw.polygon(shifted_points, fill=(0, 21, 64, 88))
    shadow = shadow.filter(ImageFilter.GaussianBlur(int(size * 0.018)))
    image.alpha_composite(shadow)

    tooth_layer = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    tooth_draw = ImageDraw.Draw(tooth_layer)
    tooth_draw.polygon(tooth_points, fill=(255, 255, 255, 255))
    tooth_draw.line(
        tooth_points + [tooth_points[0]],
        fill=(215, 229, 249, 255),
        width=max(4, int(size * 0.017)),
        joint="curve",
    )

    # Root split and enamel highlight.
    tooth_draw.line(
        [
            (size * 0.50, size * 0.67),
            (size * 0.50, size * 0.75),
            (size * 0.48, size * 0.83),
        ],
        fill=(224, 238, 252, 210),
        width=max(3, int(size * 0.012)),
        joint="curve",
    )
    tooth_draw.arc(
        (
            int(size * 0.34),
            int(size * 0.25),
            int(size * 0.56),
            int(size * 0.51),
        ),
        start=205,
        end=296,
        fill=(255, 255, 255, 210),
        width=max(4, int(size * 0.014)),
    )
    tooth_draw.ellipse(
        (
            int(size * 0.59),
            int(size * 0.30),
            int(size * 0.66),
            int(size * 0.37),
        ),
        fill=(240, 248, 255, 190),
    )

    image.alpha_composite(tooth_layer)
    return image


def main() -> None:
    ASSET_DIR.mkdir(parents=True, exist_ok=True)
    large = draw_icon(1024)
    large.save(PNG_PATH)
    sizes = [(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
    large.save(ICO_PATH, sizes=sizes)
    print(f"Generated {PNG_PATH}")
    print(f"Generated {ICO_PATH}")


if __name__ == "__main__":
    main()
