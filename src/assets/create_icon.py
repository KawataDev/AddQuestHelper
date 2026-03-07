"""
Генерация иконки L2 Quest Adder.
Запускается автоматически из build.bat перед сборкой .exe
"""
import os
import sys


def create_icon():
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError:
        print("Pillow не установлен. Устанавливаем...")
        os.system(f"{sys.executable} -m pip install Pillow")
        from PIL import Image, ImageDraw, ImageFont

    sizes = [16, 32, 48, 64, 128, 256]
    images = []

    for size in sizes:
        img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)

        # ── Фон — тёмный круг ──────────────────────────
        pad = max(1, size // 12)
        draw.ellipse(
            [pad, pad, size - pad, size - pad],
            fill=(30, 30, 50, 255)
        )
        # Обводка — синяя
        bw = max(1, size // 18)
        draw.ellipse(
            [pad, pad, size - pad, size - pad],
            outline=(137, 180, 250, 255),
            width=bw
        )

        # ── Буква Q (символ Quest) ──────────────────────
        cx, cy = size // 2, size // 2
        r = int(size * 0.26)

        # Круг Q
        qw = max(1, size // 10)
        draw.ellipse(
            [cx - r, cy - r, cx + r, cy + r],
            outline=(137, 180, 250, 255),
            width=qw
        )

        # Хвостик Q (снизу-справа)
        t = max(1, size // 10)
        x1 = cx + int(r * 0.55)
        y1 = cy + int(r * 0.55)
        x2 = cx + int(r * 1.1)
        y2 = cy + int(r * 1.1)
        draw.line([x1, y1, x2, y2], fill=(203, 166, 247, 255), width=t + 1)

        images.append(img)

    # ── Сохраняем .ico ─────────────────────────────────
    out_path = os.path.join(os.path.dirname(__file__), "icon.ico")
    images[0].save(
        out_path,
        format="ICO",
        sizes=[(s, s) for s in sizes],
        append_images=images[1:]
    )
    print(f"✅ Иконка создана: {out_path}")
    return out_path


if __name__ == "__main__":
    create_icon()


