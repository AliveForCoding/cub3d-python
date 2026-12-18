import struct
import zlib
from pathlib import Path

SIZE = 64

COLORS = {
    "north": (160, 65, 55),
    "south": (125, 55, 45),
    "west": (175, 85, 65),
    "east": (110, 70, 55),
}


def create_png(path: Path, base: tuple[int, int, int]) -> None:
    """Generate a 64x64 brick texture."""

    red, green, blue = base
    rows = []

    for y in range(SIZE):
        row = bytearray([0])

        for x in range(SIZE):
            brick_y = y % 16
            offset = 16 if (y // 16) % 2 else 0
            brick_x = (x + offset) % 32

            mortar = brick_y < 2 or brick_x < 2

            if mortar:
                pixel = (65, 60, 55)
            else:
                variation = (x * 3 + y * 5) % 20 - 10
                pixel = (
                    max(0, min(255, red + variation)),
                    max(0, min(255, green + variation)),
                    max(0, min(255, blue + variation)),
                )

            row.extend(pixel)

        rows.append(bytes(row))

    raw_data = b"".join(rows)

    def chunk(name: bytes, data: bytes) -> bytes:
        content = name + data
        return (
            struct.pack(">I", len(data))
            + content
            + struct.pack(">I", zlib.crc32(content) & 0xFFFFFFFF)
        )

    png_data = (
        b"\x89PNG\r\n\x1a\n"
        + chunk(
            b"IHDR",
            struct.pack(">IIBBBBB", SIZE, SIZE, 8, 2, 0, 0, 0),
        )
        + chunk(b"IDAT", zlib.compress(raw_data))
        + chunk(b"IEND", b"")
    )

    path.write_bytes(png_data)


def main() -> None:
    project_dir = Path(__file__).resolve().parents[1]
    texture_dir = project_dir / "textures"
    texture_dir.mkdir(exist_ok=True)

    for name, color in COLORS.items():
        create_png(texture_dir / f"{name}.png", color)
        print(f"Created {name}.png")


if __name__ == "__main__":
    main()
