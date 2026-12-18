"""Render the animated terminal banner for the KRoT55 profile README.

    pip install -e ../_brand      # pstyle (window frame + JetBrains Mono)
    python make_banner.py         # -> assets/banner.gif
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

from pstyle import palette as P
from pstyle.assets import FONTS, WIN, window

OUT = Path(__file__).parent / "assets" / "banner.gif"
W, H = 1280, 470
PROMPT = f"{P.USER}@{P.HOST}:~$ "

# (command, [output lines]) — edit freely
SESSION = [
    ("whoami", [("Dmytro Honcharenko", P.NEON, True), ("  software engineer · AI & data · automation", P.INK, False)]),
    ("cat focus.txt", [("▸ LLM apps, agents and MCP tools with Claude", P.INK, False),
                       ("▸ data analysis & visualization in Python", P.INK, False),
                       ("▸ automating everyday work with neural networks", P.INK, False)]),
    ("ls ./projects --starter", [("weather-dashboard  ds-salaries  wildfire-map", P.SERIES[2], False),
                                 ("energy-forecast  mcp-job-tracker  llm-evals", P.SERIES[2], False)]),
]


def font(size, bold=False):
    return ImageFont.truetype(str(FONTS / f"JetBrainsMono-{'Bold' if bold else 'Regular'}.ttf"), size)


def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


F, FB = font(21), font(21, True)
LINE = 31
X0 = int((WIN["x0"] + 0.035) * W)
Y0 = int((1 - WIN["y1"] + WIN["bar"]) * H) + 26


def glow_text(img, xy, text, f, color):
    """Neon text with a soft phosphor halo."""
    layer = Image.new("L", img.size, 0)
    ImageDraw.Draw(layer).text(xy, text, font=f, fill=255)
    halo = layer.filter(ImageFilter.GaussianBlur(5)).point(lambda v: int(v * 0.55))
    img.paste(Image.new("RGB", img.size, rgb(color)), (0, 0), halo)
    ImageDraw.Draw(img).text(xy, text, font=f, fill=rgb(color))


def render(lines, cursor):
    """lines: list of segments [(text, color, bold, glow)], last line may get a cursor."""
    img = BG.copy()
    d = ImageDraw.Draw(img)
    y = Y0
    for i, segs in enumerate(lines):
        x = X0
        for text, color, bold, glow in segs:
            f = FB if bold else F
            if glow:
                glow_text(img, (x, y), text, f, color)
            else:
                d.text((x, y), text, font=f, fill=rgb(color))
            x += d.textlength(text, font=f)
        if cursor and i == len(lines) - 1:
            d.rectangle([x + 2, y + 3, x + 13, y + 25], fill=rgb(P.NEON))
        y += LINE
    return img


BG = window(W, H, "KRoT55").convert("RGB")
# big signature on the right
sig = Image.new("L", (W, H), 0)
ImageDraw.Draw(sig).text((W - X0, H - 70), ">K55", font=font(86, True), fill=255, anchor="rs")
BG.paste(Image.new("RGB", (W, H), rgb(P.NEON)), (0, 0),
         sig.filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * .35)))
BG.paste(Image.new("RGB", (W, H), rgb("#0f3a1f")), (0, 0), sig)

frames, durations = [], []
done = []  # finished lines


def push(img, ms):
    frames.append(img)
    durations.append(ms)


for cmd, out in SESSION:
    for k in range(0, len(cmd) + 1, 2):
        line = [(PROMPT, P.NEON, True, False), (cmd[:k], P.INK, False, False)]
        push(render(done + [line], True), 45)
    line = [(PROMPT, P.NEON, True, False), (cmd, P.INK, False, False)]
    push(render(done + [line], True), 260)
    done.append(line)
    for text, color, glow in out:
        done.append([(text, color, glow, glow)])
    push(render(done, False), 650)

final = done + [[(PROMPT, P.NEON, True, False)]]
for b in range(6):  # blink
    push(render(final, b % 2 == 0), 480)

pal = [f.quantize(colors=96, method=Image.Quantize.MEDIANCUT) for f in frames]
OUT.parent.mkdir(parents=True, exist_ok=True)
pal[0].save(OUT, save_all=True, append_images=pal[1:], duration=durations, loop=0,
            optimize=False, disposal=1)
frames[-1].save(OUT.with_name("banner_static.png"))
print(OUT, len(frames), "frames")
