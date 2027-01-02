from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
import os

BASE = os.path.dirname(os.path.abspath(__file__))
ORIG = os.path.join(BASE, "originals")
OUT = os.path.join(BASE, "optimized")
os.makedirs(OUT, exist_ok=True)

FONT_BOLD = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
FONT_REG = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
SERIF_BOLD = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc"

W, H = 1080, 1440

ITEMS = [
    ("product1", "福到我家｜全背磁吸", "黑金书法风 · 羊年门联套装", "全背磁吸  ·  软磁门贴  ·  入户门装饰"),
    ("product2", "福乐喜至｜卡通毛绒羊", "立体植绒 · 三羊开泰", "立体毛绒  ·  卡通小羊  ·  入户门装饰"),
    ("product3", "心想Sheep成｜磁吸对联", "年轻感红黑设计 · 有钱有闲", "磁吸对联  ·  年轻感设计  ·  入户门装饰"),
    ("product4", "羊年大吉｜金羊纳福", "磁吸福字门贴 · 吉祥好运", "磁吸贴对联  ·  金羊纳福  ·  入户门装饰"),
]

def font(path, size):
    return ImageFont.truetype(path, size)

def fit_font(draw, text, path, max_size, max_width):
    size = max_size
    while size > 20:
        f = font(path, size)
        if draw.textlength(text, font=f) <= max_width:
            return f
        size -= 2
    return font(path, size)

def rounded_mask(size, radius):
    mask = Image.new("L", size, 0)
    d = ImageDraw.Draw(mask)
    d.rounded_rectangle([0, 0, size[0] - 1, size[1] - 1], radius=radius, fill=255)
    return mask

for name, headline, subtitle, points in ITEMS:
    src = Image.open(os.path.join(ORIG, f"{name}-original.jpg")).convert("RGB")

    # Background: deep festive red gradient
    canvas = Image.new("RGB", (W, H))
    px = canvas.load()
    top = (122, 10, 18)
    bottom = (176, 18, 28)
    for y in range(H):
        t = y / H
        row = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        for x in range(W):
            px[x, y] = row

    draw = ImageDraw.Draw(canvas, "RGBA")
    # Gold double border
    draw.rounded_rectangle([18, 18, W - 19, H - 19], radius=28, outline=(232, 190, 105, 255), width=3)
    draw.rounded_rectangle([30, 30, W - 31, H - 31], radius=22, outline=(232, 190, 105, 120), width=1)

    # Top pill
    pill_text = "2027 羊年新款"
    pill_font = font(FONT_BOLD, 34)
    tw = draw.textlength(pill_text, font=pill_font)
    pill_w, pill_h = int(tw + 56), 58
    pill_x, pill_y = (W - pill_w) // 2, 52
    draw.rounded_rectangle([pill_x, pill_y, pill_x + pill_w, pill_y + pill_h], radius=29, fill=(240, 198, 110, 255))
    draw.text((W // 2, pill_y + pill_h // 2), pill_text, font=pill_font, fill=(122, 10, 18), anchor="mm")

    # Headline + subtitle
    head_font = fit_font(draw, headline, SERIF_BOLD, 72, W - 120)
    draw.text((W // 2, 168), headline, font=head_font, fill=(255, 246, 224), anchor="mm",
              stroke_width=1, stroke_fill=(90, 5, 10))
    sub_font = fit_font(draw, subtitle, FONT_BOLD, 38, W - 160)
    draw.text((W // 2, 228), subtitle, font=sub_font, fill=(245, 205, 125), anchor="mm")

    # Product image, enhanced but otherwise untouched
    img = src.copy()
    img = ImageEnhance.Color(img).enhance(1.08)
    img = ImageEnhance.Contrast(img).enhance(1.05)
    img = ImageEnhance.Brightness(img).enhance(1.02)
    img = ImageEnhance.Sharpness(img).enhance(1.25)

    box = 960
    img = img.resize((box, box), Image.LANCZOS)
    ix, iy = (W - box) // 2, 272
    # soft shadow
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.rounded_rectangle([ix + 6, iy + 14, ix + box + 6, iy + box + 14], radius=36, fill=(0, 0, 0, 110))
    shadow = shadow.filter(ImageFilter.GaussianBlur(14))
    canvas = Image.alpha_composite(canvas.convert("RGBA"), shadow)
    canvas.paste(img, (ix, iy), rounded_mask((box, box), 36))
    draw = ImageDraw.Draw(canvas, "RGBA")
    draw.rounded_rectangle([ix, iy, ix + box - 1, iy + box - 1], radius=36, outline=(240, 198, 110, 255), width=4)

    # Bottom selling points
    points_font = fit_font(draw, points, FONT_BOLD, 40, W - 120)
    draw.text((W // 2, 1306), points, font=points_font, fill=(255, 246, 224), anchor="mm")
    draw.text((W // 2, 1372), "春节入户门布置 · 福字对联套装", font=font(FONT_REG, 32),
              fill=(245, 205, 125), anchor="mm")

    out_path = os.path.join(OUT, f"{name}-main-optimized.jpg")
    canvas.convert("RGB").save(out_path, "JPEG", quality=92)
    print(out_path, os.path.getsize(out_path))
