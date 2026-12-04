"""Generate every GermanBoost icon from one design (German-flag tile on dark).

Usage:  python android/tools/make_icons.py      (run from the repo root)

Outputs
  icons/icon-192.png, icons/icon-512.png       web "any" icons (rounded tile, transparent corners)
  icons/maskable-512.png                       web maskable icon (flag inside the 80% safe zone)
  android/app/src/main/res/mipmap-*/ic_launcher.png, ic_launcher_round.png   legacy launcher icons
  android/app/src/main/res/drawable-*/ic_launcher_foreground.png             adaptive-icon foreground
  android/app/src/main/res/drawable-*/splash.png                             TWA splash image
  android/store/play-icon-512.png, android/store/feature-graphic-1024x500.png  Play Store listing
"""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
BG = (15, 18, 24, 255)
BLACK = (26, 24, 29, 255)
RED = (210, 31, 43, 255)
GOLD = (255, 206, 0, 255)
SS = 4  # supersampling factor for smooth edges


def flag(w, h, radius):
    """A rounded German flag of size w x h (supersampled, then downscaled by caller)."""
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for i, c in enumerate((BLACK, RED, GOLD)):
        d.rectangle([0, round(i * h / 3), w, round((i + 1) * h / 3)], fill=c)
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 1, h - 1], radius=radius, fill=255)
    im.putalpha(mask)
    return im


def tile(size, *, bg=True, corner=0.22, flag_frac=0.62, bleed=False):
    """Square icon: optional dark rounded (or full-bleed) background with a centred flag."""
    S = size * SS
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    if bg:
        d = ImageDraw.Draw(im)
        if bleed:
            d.rectangle([0, 0, S, S], fill=BG)
        else:
            d.rounded_rectangle([0, 0, S - 1, S - 1], radius=int(S * corner), fill=BG)
    fw = int(S * flag_frac)
    fh = int(fw * 0.72)
    f = flag(fw, fh, radius=int(fw * 0.10))
    im.alpha_composite(f, ((S - fw) // 2, (S - fh) // 2))
    return im.resize((size, size), Image.LANCZOS)


def save(im, *parts):
    path = os.path.join(ROOT, *parts)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im.save(path, optimize=True)
    print("wrote", os.path.relpath(path, ROOT), im.size)


def font(px):
    for name in ("segoeuib.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf"):
        try:
            return ImageFont.truetype(name, px)
        except OSError:
            pass
    return ImageFont.load_default()


def main():
    # Web
    save(tile(192), "icons", "icon-192.png")
    save(tile(512), "icons", "icon-512.png")
    # Maskable: half-diagonal of the flag must stay inside the 40%-radius safe circle.
    save(tile(512, bleed=True, flag_frac=0.52), "icons", "maskable-512.png")

    # Android launcher icons
    res = os.path.join("android", "app", "src", "main", "res")
    densities = {"mdpi": 1, "hdpi": 1.5, "xhdpi": 2, "xxhdpi": 3, "xxxhdpi": 4}
    for name, k in densities.items():
        n = round(48 * k)
        save(tile(n), res, f"mipmap-{name}", "ic_launcher.png")
        # Round legacy icon: dark circle with flag
        S = n * SS
        rnd = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        ImageDraw.Draw(rnd).ellipse([0, 0, S - 1, S - 1], fill=BG)
        fw = int(S * 0.56); fh = int(fw * 0.72)
        rnd.alpha_composite(flag(fw, fh, int(fw * 0.10)), ((S - fw) // 2, (S - fh) // 2))
        save(rnd.resize((n, n), Image.LANCZOS), res, f"mipmap-{name}", "ic_launcher_round.png")
        # Adaptive foreground: 108dp canvas, keep art inside the 66dp safe circle.
        fg = round(108 * k)
        save(tile(fg, bg=False, flag_frac=0.50), res, f"drawable-{name}", "ic_launcher_foreground.png")
        # Splash (shown by the TWA while Chrome starts)
        sp = round(160 * k)
        save(tile(sp, bg=False, flag_frac=0.9), res, f"drawable-{name}", "splash.png")

    # Play Store assets
    save(tile(512, bleed=True, flag_frac=0.56).convert("RGB"), "android", "store", "play-icon-512.png")
    W, H = 1024, 500
    fg = Image.new("RGBA", (W * SS, H * SS), BG)
    d = ImageDraw.Draw(fg)
    fw = 250 * SS; fh = int(fw * 0.72)
    fg.alpha_composite(flag(fw, fh, int(fw * 0.10)), (70 * SS, (H * SS - fh) // 2))
    d.text((375 * SS, 150 * SS), "German", font=font(84 * SS), fill=(255, 255, 255, 255))
    tw = d.textlength("German", font=font(84 * SS))
    d.text((375 * SS + tw, 150 * SS), "Boost", font=font(84 * SS), fill=RED)
    d.text((379 * SS, 275 * SS), "Learn German A1 → C2", font=font(40 * SS), fill=(220, 224, 232, 255))
    d.text((379 * SS, 330 * SS), "Free · works offline", font=font(34 * SS), fill=GOLD)
    save(fg.resize((W, H), Image.LANCZOS).convert("RGB"), "android", "store", "feature-graphic-1024x500.png")


if __name__ == "__main__":
    main()
