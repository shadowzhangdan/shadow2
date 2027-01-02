from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
import os, textwrap

BASE = os.path.dirname(os.path.abspath(__file__))
ORIG = os.path.join(BASE, "..", "..", "xiaohongshu-main-images", "originals")
OPT = os.path.join(BASE, "..", "..", "xiaohongshu-main-images", "optimized")
FONT_BOLD = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
FONT_REG = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
SERIF_BOLD = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc"
W, H = 1080, 1440

ITEMS = [
    {
        "key": "product1", "style": "测评实测风",
        "cover": ["贴春联最怕的", "不是贴歪", "是撕下来那一下"],
        "captions": ["先看整门效果", "左边这句先读", "右边这句接上", "中间的福字是主角", "横批：福到我家", "小贴纸别乱贴，留白才高级"],
        "check_title": "贴之前先检查3件事",
        "checks": ["门面是不是金属面", "先擦灰再贴，边缘按平", "贴歪别硬撕，慢慢揭起重贴"],
        "question": ["你家贴春联", "最怕哪一步？", "评论区聊聊"],
    },
    {
        "key": "product2", "style": "抽象搞怪风",
        "cover": ["这只羊", "好像在门口", "等我下班"],
        "captions": ["整门先看一眼", "左边的羊先打招呼", "右边的羊不甘示弱", "中间这只最抢镜", "横批也要可可爱爱", "下面两只负责卖萌"],
        "check_title": "可爱归可爱，先看这3点",
        "checks": ["毛绒立体感在不在", "小羊表情有没有喜感", "整门配色会不会太花"],
        "question": ["这只羊", "你给几分？", "说说理由"],
    },
    {
        "key": "product3", "style": "年轻梗图风",
        "cover": ["新年愿望很简单", "心想Sheep成", "有钱有闲"],
        "captions": ["整门效果先上", "左边：先把心愿说出来", "右边：把期待拉满", "中间这位戴墨镜的很自信", "横批的谐音梗懂的都懂", "有钱有闲，排面拉满"],
        "check_title": "年轻人的春联，先看这3点",
        "checks": ["梗能不能一眼看懂", "红黑配色够不够醒目", "拍照发圈会不会出片"],
        "question": ["你的新年愿望", "是暴富还是躺平？", "评论区许愿"],
    },
    {
        "key": "product4", "style": "家居氛围风",
        "cover": ["门一贴上", "年味自己", "就进屋了"],
        "captions": ["整门氛围感拉满", "左边金羊纳福", "右边好运来", "中间福字压得住场", "横批：羊年大吉", "下面两只小金羊收尾"],
        "check_title": "想要氛围感，先看这3点",
        "checks": ["红金配色和门搭不搭", "福字够不够醒目", "小贴纸位置别太挤"],
        "question": ["你家今年的门", "准备走什么风？", "传统还是可爱"],
    },
]

def font(path, size):
    return ImageFont.truetype(path, size)

def fit_font(draw, text, path, max_size, max_width):
    size = max_size
    while size > 18:
        f = font(path, size)
        if draw.textlength(text, font=f) <= max_width:
            return f
        size -= 2
    return font(path, size)

def bg_canvas():
    canvas = Image.new("RGB", (W, H))
    px = canvas.load()
    top, bottom = (122, 10, 18), (176, 18, 28)
    for y in range(H):
        t = y / H
        row = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        for x in range(W):
            px[x, y] = row
    d = ImageDraw.Draw(canvas, "RGBA")
    d.rounded_rectangle([18, 18, W - 19, H - 19], radius=28, outline=(232, 190, 105, 255), width=3)
    return canvas

def enhance(img):
    img = ImageEnhance.Color(img).enhance(1.07)
    img = ImageEnhance.Contrast(img).enhance(1.04)
    img = ImageEnhance.Sharpness(img).enhance(1.2)
    return img

def paste_cover(canvas, img, box, xy, radius=32):
    img = img.resize(box, Image.LANCZOS)
    mask = Image.new("L", box, 0)
    md = ImageDraw.Draw(mask)
    md.rounded_rectangle([0, 0, box[0] - 1, box[1] - 1], radius=radius, fill=255)
    canvas.paste(img, xy, mask)
    d = ImageDraw.Draw(canvas, "RGBA")
    d.rounded_rectangle([xy[0], xy[1], xy[0] + box[0] - 1, xy[1] + box[1] - 1], radius=radius,
                        outline=(240, 198, 110, 255), width=4)
    return canvas

def crop_frac(img, fx0, fy0, fx1, fy1):
    w, h = img.size
    return img.crop((int(w * fx0), int(h * fy0), int(w * fx1), int(h * fy1)))

for item in ITEMS:
    key = item["key"]
    out_dir = os.path.join(BASE, key)
    os.makedirs(out_dir, exist_ok=True)
    src = enhance(Image.open(os.path.join(ORIG, f"{key}-original.jpg")).convert("RGB"))
    opt = Image.open(os.path.join(OPT, f"{key}-main-optimized.jpg")).convert("RGB")

    # 1 cover
    c = bg_canvas()
    d = ImageDraw.Draw(c, "RGBA")
    y = 92
    for line in item["cover"]:
        f = fit_font(d, line, SERIF_BOLD, 84, W - 140)
        d.text((W // 2, y), line, font=f, fill=(255, 246, 224), anchor="mm",
               stroke_width=1, stroke_fill=(90, 5, 10))
        y += 104
    c = paste_cover(c, src, (920, 920), ((W - 920) // 2, 430))
    c.save(os.path.join(out_dir, "01-cover.jpg"), "JPEG", quality=92)

    # 2 full optimized main
    opt.resize((W, H), Image.LANCZOS).save(os.path.join(out_dir, "02-full.jpg"), "JPEG", quality=92)

    # 3-8 detail crops with captions
    crops = [
        (0.00, 0.10, 0.32, 1.00),
        (0.68, 0.10, 1.00, 1.00),
        (0.28, 0.20, 0.72, 0.68),
        (0.18, 0.02, 0.82, 0.30),
        (0.16, 0.60, 0.84, 1.00),
    ]
    # captions[0] is for full view; detail captions follow
    detail_caps = item["captions"][1:]
    for i, (box, cap) in enumerate(zip(crops, detail_caps), start=3):
        c = bg_canvas()
        d = ImageDraw.Draw(c, "RGBA")
        f = fit_font(d, cap, FONT_BOLD, 56, W - 140)
        d.text((W // 2, 120), cap, font=f, fill=(255, 246, 224), anchor="mm")
        part = crop_frac(src, *box)
        # fit into 960x1080 keeping aspect, center crop to fill
        target_ratio = 960 / 1080
        pw, ph = part.size
        if pw / ph > target_ratio:
            nw = int(ph * target_ratio)
            part = part.crop(((pw - nw) // 2, 0, (pw + nw) // 2, ph))
        else:
            nh = int(pw / target_ratio)
            part = part.crop((0, (ph - nh) // 2, pw, (ph + nh) // 2))
        c = paste_cover(c, part, (960, 1080), ((W - 960) // 2, 220))
        c.save(os.path.join(out_dir, f"{i:02d}-detail.jpg"), "JPEG", quality=92)

    # 8 checklist card
    c = bg_canvas()
    d = ImageDraw.Draw(c, "RGBA")
    f = fit_font(d, item["check_title"], SERIF_BOLD, 68, W - 140)
    d.text((W // 2, 170), item["check_title"], font=f, fill=(255, 246, 224), anchor="mm")
    y = 330
    for idx, chk in enumerate(item["checks"], 1):
        d.rounded_rectangle([90, y - 62, W - 90, y + 62], radius=28, fill=(255, 246, 224, 235))
        d.ellipse([120, y - 34, 188, y + 34], fill=(176, 18, 28))
        d.text((154, y), str(idx), font=font(FONT_BOLD, 40), fill=(255, 246, 224), anchor="mm")
        cf = fit_font(d, chk, FONT_BOLD, 42, W - 330)
        d.text((220, y), chk, font=cf, fill=(90, 10, 14), anchor="lm")
        y += 170
    c = paste_cover(c, src, (760, 520), ((W - 760) // 2, 830))
    c.save(os.path.join(out_dir, "08-checklist.jpg"), "JPEG", quality=92)

    # 9 question card
    c = bg_canvas()
    d = ImageDraw.Draw(c, "RGBA")
    c = paste_cover(c, src, (880, 760), ((W - 880) // 2, 90))
    d = ImageDraw.Draw(c, "RGBA")
    y = 980
    for line in item["question"]:
        f = fit_font(d, line, SERIF_BOLD, 76, W - 140)
        d.text((W // 2, y), line, font=f, fill=(255, 246, 224), anchor="mm",
               stroke_width=1, stroke_fill=(90, 5, 10))
        y += 110
    c.save(os.path.join(out_dir, "09-question.jpg"), "JPEG", quality=92)
    print(key, item["style"], "done")
