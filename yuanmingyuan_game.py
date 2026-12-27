# -*- coding: utf-8 -*-
"""圆明园·时光之旅 —— 蛇棋玩法 × 圆明园历史科普（pygame 图形版）。

以圆明园近三百年历史为“时光之路”：掷骰子前进，踩到虹桥读到一段佳话并前进，
踩到劫难回到过去；踩到“？”问答格回答历史知识题，答对前进 3 格。
从 1707 年的赐园起点出发，先恰好抵达第 100 格“今日圆明园”者获胜。

运行方式
--------
    python yuanmingyuan_game.py             # 打开窗口，按数字键 1~5 选模式
    python yuanmingyuan_game.py --selftest  # 无窗口自检：虚拟显示跑完整对局

操作
----
    空格 / 点击“掷骰子”按钮 : 轮到你时掷骰子
    空格 / 点击任意处       : 关闭知识卡片
    1~4 / A~D / 点击选项    : 回答知识问答
    R                       : 回到模式选择，重新开始
    ESC / 关闭窗口          : 退出
"""

import math
import os
import random
import sys

try:
    import pygame
except ImportError:
    print("未找到 pygame，请先安装：pip install pygame")
    sys.exit(1)

# ---------------------------------------------------------------- 科普内容

SIZE = 100

# 虹桥：佳话 -> 前进
LADDERS = {
    3: 12, 17: 25, 21: 33, 29: 41, 36: 48, 44: 57,
    49: 58, 88: 96, 92: 99,
}
# 劫难：历史事件 -> 后退
SNAKES = {
    61: 46, 68: 52, 72: 54, 76: 62, 80: 69, 83: 71, 87: 75,
}
TRANSPORT = {**LADDERS, **SNAKES}

# 事件知识卡片：格子 -> (标题, 正文)
EVENTS = {
    3:  ("1709·御园得名", "康熙帝亲题“圆明园”匾额，赐予皇四子胤禛。“圆而入神，明而普照”，寄托着帝王对修身治国的期许。"),
    17: ("1725·御园理政", "雍正帝扩建朝政区，此后清帝长年在此居住听政，圆明园成为紫禁城之外的第二政治中心。"),
    21: ("1744·四十景", "乾隆九年，园中四十景全部落成，宫廷画师绘成《圆明园四十景图咏》，一景一诗一画。"),
    29: ("1747·西洋楼", "乾隆帝命传教士郎世宁、蒋友仁设计西洋楼，欧洲巴洛克艺术与中式园林在此相遇。"),
    36: ("1759·中西合璧", "西洋楼景区建成，欧式宫殿、喷泉“水法”与湖山亭台交相辉映，堪称世界园林史上的奇观。"),
    44: ("水力钟", "海晏堂前，十二生肖兽首按时辰轮流喷水，正午十二时一齐喷涌，时人称之为“水力钟”。"),
    49: ("文源阁藏书", "文源阁庋藏《四库全书》，与文渊阁、文津阁等并称“四库七阁”，是皇家藏书楼之一。"),
    88: ("1988·遗址公园", "圆明园遗址公园正式开放，考古发掘与保护研究持续推进，残迹成为最深刻的历史课堂。"),
    92: ("兽首归来", "2000 年起牛首、猴首、虎首、猪首相继回归，2020 年马首归园，漂泊百年的国宝回家了。"),
    61: ("嘉道中衰", "国库日渐拮据，园庭修缮难以为继，盛清气象慢慢黯淡下来。"),
    68: ("1860·兵临园下", "1860 年 10 月，英法联军攻入北京，劫掠的魔爪伸向了这座“万园之园”。"),
    72: ("1860·三日大火", "10 月 18 日至 19 日，联军纵火焚园，大火三日不熄，名园化为焦土，成为中国近代史上最沉痛的一页。"),
    76: ("国宝流散", "大量文物珍宝被劫掠一空，流散于世界各地，至今仍在陆续回归。"),
    80: ("1900·再遭劫难", "1900 年八国联军侵入北京，圆明园遗存再遭洗劫，古树残垣毁坏殆尽。"),
    83: ("残园之殇", "清末民初，石构件与木料屡遭盗运拆卖，昔日御园只剩断壁残垣。"),
    87: ("盗掘之患", "近代以来仍有不法分子盗掘、倒卖文物，守护遗产的路依然任重道远。"),
}

# 问答格：格子 -> (问题, [四个选项], 正确下标, 解析)
QUESTIONS = {
    6:  ("圆明园之名由哪位皇帝题写？", ["雍正", "康熙", "乾隆", "嘉庆"], 1,
         "1709 年，康熙帝亲题“圆明园”匾额赐予皇四子胤禛。"),
    11: ("“圆明”二字的寓意是？", ["圆月映照明湖", "圆而入神，明而普照", "圆满光明如月", "圆梦光明未来"], 1,
         "康熙帝以“圆而入神，明而普照”释名，寓意个人修养与治国之道。"),
    19: ("清帝长期“园居理政”始于哪位皇帝？", ["康熙", "乾隆", "雍正", "嘉庆"], 2,
         "雍正即位后扩建朝政区并长住园中，圆明园从此成为帝国第二政治中心。"),
    28: ("《圆明园四十景图咏》绘成于哪一年？", ["康熙五十年", "雍正八年", "乾隆九年", "嘉庆元年"], 2,
         "1744 年（乾隆九年）四十景告成，宫廷画师奉旨绘成诗画图谱。"),
    35: ("主持设计西洋楼的传教士是？", ["郎世宁", "利玛窦", "汤若望", "南怀仁"], 0,
         "意大利传教士郎世宁负责建筑设计，蒋友仁负责“水法”（喷泉）。"),
    43: ("十二生肖兽首原本的功能是？", ["门前石狮", "屋顶脊兽", "纯装饰雕像", "喷泉水钟"], 3,
         "兽首是海晏堂前喷泉的出水口，按十二时辰轮流喷水报时。"),
    51: ("文源阁专门收藏哪部巨著？", ["《永乐大典》", "《四库全书》", "《古今图书集成》", "《康熙字典》"], 1,
         "文源阁是“四库七阁”之一，庋藏抄本《四库全书》。"),
    66: ("1860 年焚毁圆明园的是哪支军队？", ["英法联军", "八国联军", "日本关东军", "俄国哥萨克"], 0,
         "1860 年第二次鸦片战争中英法联军劫掠焚园；1900 年八国联军又劫掠一次。"),
    79: ("圆明园遗址公园于哪一年开放？", ["1979 年", "1988 年", "1997 年", "2008 年"], 1,
         "1988 年 6 月，圆明园遗址公园正式向社会开放。"),
    90: ("2020 年回归圆明园的兽首是？", ["马首", "猴首", "虎首", "猪首"], 0,
         "马首铜像 2020 年 12 月回归圆明园，是首件回归园内的流失兽首。"),
}

# 时代分区：格号范围 -> (名称, 底色)
ERAS = [
    (1, 12, "康熙赐园", (242, 232, 207)),
    (13, 26, "雍正御园", (235, 223, 196)),
    (27, 58, "乾隆鼎盛", (249, 239, 211)),
    (59, 66, "嘉道中衰", (227, 217, 199)),
    (67, 84, "庚申劫难", (221, 205, 197)),
    (85, 100, "涅槃新生", (224, 234, 216)),
]

WIN_BODY = ("恭喜 {name}！从 1707 年的赐园起点，走到今天的遗址公园，"
            "你走完了圆明园近三百年的时光之旅。雨果曾写道："
            "“在世界的某个角落，有一个世界奇迹。这个奇迹叫圆明园。”"
            "铭记历史，守护文明。")


def era_of(cell):
    for lo, hi, name, color in ERAS:
        if lo <= cell <= hi:
            return name, color
    return "时光之路", (244, 236, 214)


# ---------------------------------------------------------------- 尺寸布局

CELL = 64
BOARD_PX = CELL * 10
BOARD_X, BOARD_Y = 24, 24
FOOT_Y = BOARD_Y + BOARD_PX
PANEL_X = BOARD_X + BOARD_PX + 20
W, H = 960, 720

PANEL_RECT = pygame.Rect(PANEL_X - 12, 14, 274, H - 28)
CONTENT_X = PANEL_X + 4
DICE_RECT = pygame.Rect(767, 174, 76, 76)
ROLL_BUTTON_RECT = pygame.Rect(CONTENT_X, 258, 248, 40)
CARD_RECT = pygame.Rect(190, 170, 580, 320)
QUIZ_RECT = pygame.Rect(190, 140, 580, 400)
QUIZ_OPTION_RECTS = [pygame.Rect(230, 280 + i * 54, 500, 44) for i in range(4)]

# ---------------------------------------------------------------- 颜色
# 清宫御苑 · 水墨丹青：宣纸、朱砂、鎏金、松烟墨、青瓷

BG = (28, 27, 25)
PANEL_BG = (246, 238, 218)
TEXT = (52, 46, 38)
TEXT_DIM = (118, 108, 92)
TEXT_GOLD = (158, 98, 40)
GOLD = (196, 152, 72)
GOLD_LIGHT = (232, 196, 120)
GOLD_DARK = (132, 96, 42)
VERMILION = (168, 52, 40)
VERMILION_LIGHT = (198, 72, 52)
LACQUER = (76, 38, 30)
LACQUER_DARK = (48, 24, 20)
CELADON = (86, 128, 114)
INK_SOFT = (96, 88, 76)
PARCHMENT = (246, 238, 218)
PARCHMENT_ALT = (238, 229, 207)
PARCHMENT_DEEP = (224, 212, 186)
INK = (48, 44, 38)

CELL_GOAL = (238, 196, 104)
GRID_LINE = (196, 180, 144)
FRAME = (92, 50, 36)
BRIDGE_DARK = (158, 58, 42)
BRIDGE_LIGHT = (226, 184, 104)
ASH_DARK = (66, 52, 48)
ASH_LIGHT = (158, 68, 52)
TOKEN_EDGE = (120, 88, 38)
BUTTON = (172, 54, 42)
BUTTON_HOVER = (200, 74, 52)
BUTTON_OFF = (142, 132, 116)
PLAYER_COLORS = [(194, 58, 50), (56, 104, 168), (52, 138, 102), (214, 142, 44)]
CARD_BG = (248, 241, 224)
CARD_BORDER = (168, 60, 40)
CARD_TITLE = (146, 48, 36)
CARD_TEXT = (58, 52, 44)
CARD_DIM = (132, 118, 98)

# ---------------------------------------------------------------- 节奏参数

ROLL_ANIM_MS = 620
FLICKER_MS = 80
BOT_THINK_MS = 650
BOT_CARD_MS = 1600
BOT_QUIZ_MS = 1100
BOT_QUIZ_SKILL = 0.6
PAUSE_MS = 800
HOP_CPS = 9.0

TOKEN_OFFSETS = [(-13, -13), (13, -13), (-13, 13), (13, 13)]

PIP_MAP = {
    1: [(0, 0)],
    2: [(-1, -1), (1, 1)],
    3: [(-1, -1), (0, 0), (1, 1)],
    4: [(-1, -1), (1, -1), (-1, 1), (1, 1)],
    5: [(-1, -1), (0, 0), (1, 1), (-1, 1), (1, -1)],
    6: [(-1, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (1, 1)],
}

QUIZ_KEYS = {
    pygame.K_1: 0, pygame.K_2: 1, pygame.K_3: 2, pygame.K_4: 3,
    pygame.K_KP1: 0, pygame.K_KP2: 1, pygame.K_KP3: 2, pygame.K_KP4: 3,
    pygame.K_a: 0, pygame.K_b: 1, pygame.K_c: 2, pygame.K_d: 3,
}

# ---------------------------------------------------------------- 字体

def get_font_paths():
    """获取系统字体路径列表"""
    import os
    font_dirs = []
    
    # Windows 字体目录
    windir = os.environ.get('WINDIR', r'C:\Windows')
    font_dirs.append(os.path.join(windir, 'Fonts'))
    
    # 用户字体目录
    localappdata = os.environ.get('LOCALAPPDATA', '')
    if localappdata:
        user_fonts = os.path.join(localappdata, 'Microsoft', 'Windows', 'Fonts')
        if os.path.exists(user_fonts):
            font_dirs.append(user_fonts)
    
    return font_dirs


def find_font_file(filename):
    """查找字体文件"""
    for font_dir in get_font_paths():
        font_path = os.path.join(font_dir, filename)
        if os.path.exists(font_path):
            return font_path
    return None


def load_fonts():
    """中文字体加载：楷体题字 / 宋体小标 / 雅黑正文，逐级兜底确保兼容性。"""
    sans = ['msyh.ttc', 'msyhbd.ttc', 'Deng.ttf', 'simhei.ttf', 'simsun.ttc']
    bold = ['msyhbd.ttc', 'msyh.ttc', 'Dengb.ttf', 'simhei.ttf', 'simsun.ttc']
    kai = ['simkai.ttf', 'STKAITI.TTF', 'STXINGKA.TTF', 'simsun.ttc', 'msyh.ttc']
    song = ['simsun.ttc', 'STZHONGS.TTF', 'msyhbd.ttc', 'msyh.ttc']

    def pick(size, candidates):
        for filename in candidates:
            font_path = find_font_file(filename)
            if font_path:
                try:
                    return pygame.font.Font(font_path, size)
                except Exception:
                    pass
        try:
            return pygame.font.Font(None, size)
        except Exception:
            return pygame.font.Font(None, 24)

    return {
        "huge": pick(48, kai),
        "title": pick(26, song),
        "big": pick(23, song),
        "normal": pick(16, sans),
        "small": pick(13, sans),
        "cell": pick(12, bold),
        "marker": pick(15, bold),
        "seal": pick(17, kai),
        "hero": pick(34, kai),
    }


# ---------------------------------------------------------------- 几何工具

def cell_rc(n):
    """格号 -> (从下往上的行 i, 列 col)，蛇形排布。"""
    i, k = divmod(n - 1, 10)
    col = k if i % 2 == 0 else 9 - k
    return i, col


def cell_center(n):
    i, col = cell_rc(n)
    return (BOARD_X + col * CELL + CELL // 2,
            BOARD_Y + (9 - i) * CELL + CELL // 2)


def start_token_pos(idx):
    """第 0 格（起点条）上棋子的位置。"""
    return (BOARD_X + 70 + idx * 48, FOOT_Y + 26)


def ipt(pt):
    """将单个点或点列转换为整数坐标。"""
    if isinstance(pt[0], (tuple, list)):
        return [(int(p[0]), int(p[1])) for p in pt]
    return (int(pt[0]), int(pt[1]))


def lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def wrap_text(text, width):
    return [text[i:i + width] for i in range(0, len(text), width)]


def wrap_text_px(text, font, max_width):
    """按实际像素宽度换行，兼容中文与数字/西文混排。"""
    lines, cur = [], ""
    for ch in text:
        if ch == "\n":
            lines.append(cur)
            cur = ""
            continue
        trial = cur + ch
        if font.size(trial)[0] <= max_width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = ch
    if cur:
        lines.append(cur)
    return lines


def fit_text(text, font, max_width):
    if font.size(text)[0] <= max_width:
        return text
    while text and font.size(text + "…")[0] > max_width:
        text = text[:-1]
    return text + "…"


def blend(c1, c2, t):
    return tuple(int(a + (b - a) * t) for a, b in zip(c1, c2))


def draw_corner_brackets(surf, rect, color, length=14, width=2):
    """四角回纹包角。"""
    x1, y1, x2, y2 = rect.left, rect.top, rect.right, rect.bottom
    for (sx, sy) in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
        cx = x1 if sx > 0 else x2
        cy = y1 if sy > 0 else y2
        pygame.draw.line(surf, color, (cx, cy), (cx + sx * length, cy), width)
        pygame.draw.line(surf, color, (cx, cy), (cx, cy + sy * length), width)
        pygame.draw.line(surf, blend(color, PARCHMENT, 0.4),
                         (cx + sx * 5, cy + sy * 5),
                         (cx + sx * (length - 4), cy + sy * 5), 1)
        pygame.draw.line(surf, blend(color, PARCHMENT, 0.4),
                         (cx + sx * 5, cy + sy * 5),
                         (cx + sx * 5, cy + sy * (length - 4)), 1)


def draw_divider(surf, x1, x2, y, color=GOLD):
    mid = (x1 + x2) // 2
    line_color = blend(color, PARCHMENT, 0.45)
    pygame.draw.line(surf, line_color, (x1, y), (mid - 9, y), 1)
    pygame.draw.line(surf, line_color, (mid + 9, y), (x2, y), 1)
    pygame.draw.polygon(surf, color, [(mid, y - 4), (mid + 5, y),
                                      (mid, y + 4), (mid - 5, y)])


def draw_seal(surf, rect, text, font, fill=VERMILION, fg=(250, 240, 220)):
    """朱文方印，两字竖排。"""
    pygame.draw.rect(surf, fill, rect, border_radius=3)
    pygame.draw.rect(surf, blend(fill, (255, 255, 255), 0.28),
                     rect, 1, border_radius=3)
    pygame.draw.rect(surf, fg, rect.inflate(-5, -5), 1, border_radius=2)
    chars = list(text)[:2]
    if len(chars) == 1:
        img = font.render(chars[0], True, fg)
        surf.blit(img, img.get_rect(center=rect.center))
    else:
        for k, ch in enumerate(chars):
            img = font.render(ch, True, fg)
            cy = rect.y + rect.height * (0.29 + 0.42 * k)
            surf.blit(img, img.get_rect(center=(rect.centerx, cy)))


def quad_points(p0, p1, p2, steps=48):
    pts = []
    for k in range(steps + 1):
        t = k / steps
        u = 1 - t
        pts.append((u * u * p0[0] + 2 * u * t * p1[0] + t * t * p2[0],
                    u * u * p0[1] + 2 * u * t * p1[1] + t * t * p2[1]))
    return pts


def draw_lotus_watermark(surf, cx, cy, scale=1.0, color=(110, 145, 128)):
    """淡墨莲花水印，用于卷轴留白点缀。"""
    layer = pygame.Surface((int(120 * scale), int(120 * scale)), pygame.SRCALPHA)
    c = (int(cx), int(cy))
    ox, oy = 60 * scale, 66 * scale
    rgba = (*color, 42)
    for angle in (-62, -32, 0, 32, 62):
        rad = math.radians(angle)
        tip = (ox + math.sin(rad) * 42 * scale, oy - math.cos(rad) * 46 * scale)
        left = (ox + math.sin(rad - 0.30) * 15 * scale, oy - 8 * scale)
        right = (ox + math.sin(rad + 0.30) * 15 * scale, oy - 8 * scale)
        pygame.draw.polygon(layer, rgba, [(ox, oy), left, tip, right])
    pygame.draw.ellipse(layer, (*color, 32),
                        (ox - 46 * scale, oy + 12 * scale,
                         92 * scale, 14 * scale))
    surf.blit(layer, (int(cx - ox), int(cy - oy)))


# ---------------------------------------------------------------- 缓存美术图层

ART = {}


def ensure_art(fonts):
    """首次渲染时生成并缓存静态水墨图层，避免每帧重复绘制。"""
    if ART.get("fonts") is fonts:
        return
    ART.clear()
    ART["fonts"] = fonts
    ART["bg"] = build_desk_bg(fonts)
    ART["board"] = build_board(fonts)
    ART["panel"] = build_panel_base(fonts)
    ART["setup"] = build_setup_bg(fonts)


def build_desk_bg(fonts):
    """深色紫檀案几底纹 + 棋盘漆框 + 起点卷轴页脚 + 面板外框。"""
    s = pygame.Surface((W, H))
    for y in range(H):
        t = y / max(1, H - 1)
        pygame.draw.line(s, blend((38, 34, 30), (22, 24, 23), t), (0, y), (W, y))
    rng = random.Random(1707)
    grain = pygame.Surface((W, H), pygame.SRCALPHA)
    for _ in range(140):
        x, y = rng.randrange(W), rng.randrange(H)
        length = rng.randrange(30, 180)
        pygame.draw.line(grain, (210, 180, 130, rng.randrange(4, 11)),
                         (x, y), (x + length, y + rng.randrange(-2, 3)), 1)
    s.blit(grain, (0, 0))

    # 整窗外框
    pygame.draw.rect(s, GOLD_DARK, (6, 6, W - 12, H - 12), 1)
    draw_corner_brackets(s, pygame.Rect(6, 6, W - 12, H - 12), GOLD, 22, 2)

    # 棋盘朱漆装裱框
    mat = pygame.Rect(BOARD_X - 12, BOARD_Y - 12, BOARD_PX + 24, BOARD_PX + 24)
    pygame.draw.rect(s, LACQUER_DARK, mat, border_radius=6)
    pygame.draw.rect(s, LACQUER, mat.inflate(-6, -6), border_radius=4)
    pygame.draw.rect(s, GOLD, mat, 2, border_radius=6)
    pygame.draw.rect(s, GOLD_DARK, mat.inflate(-10, -10), 1, border_radius=3)
    draw_corner_brackets(s, mat.inflate(-4, -4), GOLD_LIGHT, 20, 2)

    # 起点页脚卷轴
    foot = pygame.Rect(BOARD_X - 12, FOOT_Y + 10, BOARD_PX + 24, 34)
    pygame.draw.rect(s, LACQUER, foot, border_radius=5)
    pygame.draw.rect(s, GOLD_DARK, foot, 1, border_radius=5)
    pygame.draw.line(s, blend(GOLD, LACQUER, 0.4),
                     (foot.x + 12, foot.y + 4), (foot.right - 12, foot.y + 4), 1)
    img = fonts["small"].render("起点 · 1707 康熙赐园", True, GOLD_LIGHT)
    s.blit(img, (foot.right - img.get_width() - 18, foot.y + 10))
    for k in range(7):
        x = foot.x + 16 + k * 22
        pygame.draw.arc(s, GOLD_DARK, (x, foot.y + 14, 18, 12), 180, 360, 1)

    # 右侧面板漆框
    pygame.draw.rect(s, LACQUER_DARK, PANEL_RECT, border_radius=8)
    pygame.draw.rect(s, GOLD_DARK, PANEL_RECT, 1, border_radius=8)
    draw_corner_brackets(s, PANEL_RECT, GOLD, 16, 2)
    return s


def build_setup_bg(fonts):
    """模式选择：水墨远山、湖波、亭台、垂柳与朱印。"""
    s = pygame.Surface((W, H))
    for y in range(H):
        t = y / max(1, H - 1)
        pygame.draw.line(s, blend((246, 239, 220), (231, 220, 194), t),
                         (0, y), (W, y))
    rng = random.Random(1860)
    wash = pygame.Surface((W, H), pygame.SRCALPHA)

    # 远山三层淡墨
    ranges = [
        ([(0, 240), (110, 188), (215, 226), (340, 152), (460, 214),
          (610, 138), (750, 206), (880, 164), (960, 210), (960, 520), (0, 520)],
         (72, 88, 82, 24)),
        ([(0, 296), (130, 236), (260, 280), (420, 214), (560, 276),
          (700, 220), (840, 268), (960, 232), (960, 520), (0, 520)],
         (58, 72, 68, 30)),
        ([(0, 650), (120, 604), (270, 634), (420, 586), (600, 636),
          (780, 590), (960, 628), (960, 720), (0, 720)],
         (54, 66, 62, 26)),
    ]
    for poly, color in ranges:
        pygame.draw.polygon(wash, color, poly)
    # 以乘法蒙版让山脚渐隐于云雾，消除水平硬边
    fade = pygame.Surface((W, H), pygame.SRCALPHA)
    pygame.draw.rect(fade, (255, 255, 255, 255), (0, 0, W, 280))
    for y in range(280, 470):
        a = int(255 * (1 - (y - 280) / 190.0) ** 1.3)
        pygame.draw.line(fade, (255, 255, 255, max(0, a)), (0, y), (W, y), 1)
    wash.blit(fade, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)

    # 湖面涟漪
    for k in range(26):
        y = 560 + k * 5
        x = rng.randrange(20, 760)
        length = rng.randrange(40, 190)
        pygame.draw.line(wash, (92, 126, 116, rng.randrange(18, 40)),
                         (x, y), (x + length, y), 1)
    # 远亭剪影（右上角，飞檐翘角）
    pav = (760, 288)
    ink = (62, 66, 60, 78)
    for dy, wide, rise in ((0, 54, 18), (22, 40, 13)):
        y0 = pav[1] + dy
        pygame.draw.polygon(wash, ink, [
            (pav[0] - wide - 10, y0 - 4),
            (pav[0] - wide + 4, y0 - 2),
            (pav[0] - 24, y0 - rise),
            (pav[0] + 24, y0 - rise),
            (pav[0] + wide - 4, y0 - 2),
            (pav[0] + wide + 10, y0 - 4),
            (pav[0] + wide - 6, y0 + 3),
            (pav[0] - wide + 6, y0 + 3)])
    pygame.draw.rect(wash, ink, (pav[0] - 30, pav[1] + 26, 60, 18))
    pygame.draw.rect(wash, ink, (pav[0] - 38, pav[1] + 44, 76, 5))
    for px in (-24, -8, 8, 24):
        pygame.draw.line(wash, ink, (pav[0] + px, pav[1] + 2),
                         (pav[0] + px, pav[1] + 26), 2)

    # 左上角垂柳
    pygame.draw.line(wash, (70, 86, 74, 130), (0, 46), (140, 96), 3)
    for k in range(9):
        x0 = 16 + k * 14
        y0 = 52 + k * 5
        drop = 70 + (k % 4) * 28
        pts = quad_points((x0, y0), (x0 + 16, y0 + drop * 0.6),
                          (x0 - 4, y0 + drop), 14)
        pygame.draw.lines(wash, (72, 104, 86, 95), False, ipt(pts), 1)
        for t in (0.35, 0.62, 0.85):
            p = pts[int(t * 14)]
            pygame.draw.line(wash, (72, 104, 86, 120),
                             ipt(p), (int(p[0] + 6), int(p[1] + 4)), 2)

    # 宣纸纤维
    for _ in range(420):
        x, y = rng.randrange(W), rng.randrange(H)
        pygame.draw.line(wash, (120, 100, 70, rng.randrange(4, 10)),
                         (x, y), (x + rng.randrange(6, 26), y), 1)
    s.blit(wash, (0, 0))

    # 装裱金框
    frame = pygame.Rect(10, 10, W - 20, H - 20)
    pygame.draw.rect(s, GOLD_DARK, frame, 2)
    pygame.draw.rect(s, blend(GOLD, PARCHMENT, 0.5), frame.inflate(-8, -8), 1)
    draw_corner_brackets(s, frame, VERMILION, 26, 2)
    return s


def build_board(fonts):
    """装裱宣纸棋盘：朝代底色、拱桥、墨烟、题号与特殊格印记。"""
    s = pygame.Surface((BOARD_PX, BOARD_PX), pygame.SRCALPHA)
    rng = random.Random(1709)

    # 底层宣纸
    s.fill((246, 239, 220))
    for n in range(1, SIZE + 1):
        i, col = cell_rc(n)
        x, y = col * CELL, (9 - i) * CELL
        rect = pygame.Rect(x, y, CELL, CELL)
        color = CELL_GOAL if n == SIZE else era_of(n)[1]
        if (i + col) % 2:
            color = blend(color, (255, 252, 240), 0.22)
        pygame.draw.rect(s, color, rect)
        # 细微纸纹（不透明淡墨，避免破坏棋盘层 alpha）
        grain_color = blend(color, (140, 124, 96), 0.14)
        for _ in range(3):
            gx, gy = x + rng.randrange(4, CELL - 10), y + rng.randrange(4, CELL - 4)
            pygame.draw.line(s, grain_color,
                             (gx, gy), (gx + rng.randrange(6, 16), gy), 1)
        pygame.draw.rect(s, GRID_LINE, rect, 1)
        if n > 1 and era_of(n)[0] != era_of(n - 1)[0]:
            pygame.draw.line(s, GOLD_DARK, (x, y), (x + CELL, y), 2)

    # 特殊格底纹（采用不透明混色，保持棋盘图层完整不透明）
    for n in LADDERS:
        i, col = cell_rc(n)
        tint = blend(era_of(n)[1], (226, 188, 120), 0.30)
        pygame.draw.rect(s, tint,
                         (col * CELL + 1, (9 - i) * CELL + 1, CELL - 2, CELL - 2))
    for n in SNAKES:
        i, col = cell_rc(n)
        tint = blend(era_of(n)[1], (150, 78, 62), 0.25)
        pygame.draw.rect(s, tint,
                         (col * CELL + 1, (9 - i) * CELL + 1, CELL - 2, CELL - 2))
    for n in QUESTIONS:
        i, col = cell_rc(n)
        tint = blend(era_of(n)[1], (214, 174, 96), 0.26)
        pygame.draw.rect(s, tint,
                         (col * CELL + 1, (9 - i) * CELL + 1, CELL - 2, CELL - 2))

    # 路径层（先画路径，题号压在上面更清晰）
    paths = pygame.Surface((BOARD_PX, BOARD_PX), pygame.SRCALPHA)
    for a, b in LADDERS.items():
        draw_bridge(paths, (cell_center(a)[0] - BOARD_X, cell_center(a)[1] - BOARD_Y),
                    (cell_center(b)[0] - BOARD_X, cell_center(b)[1] - BOARD_Y))
    for a, b in SNAKES.items():
        draw_ruin(paths, (cell_center(a)[0] - BOARD_X, cell_center(a)[1] - BOARD_Y),
                  (cell_center(b)[0] - BOARD_X, cell_center(b)[1] - BOARD_Y))
    s.blit(paths, (0, 0))

    # 题号与格内纹章
    for n in range(1, SIZE + 1):
        i, col = cell_rc(n)
        x, y = col * CELL, (9 - i) * CELL
        rect = pygame.Rect(x, y, CELL, CELL)
        num_color = (118, 76, 32) if n == SIZE else (104, 92, 70)
        img = fonts["cell"].render(str(n), True, num_color)
        s.blit(img, (x + 4, y + 3))
        if n in QUESTIONS:
            pygame.draw.circle(s, (250, 241, 216), rect.center, 16)
            pygame.draw.circle(s, GOLD, rect.center, 16, 2)
            pygame.draw.circle(s, GOLD_DARK, rect.center, 13, 1)
            img = fonts["marker"].render("？", True, VERMILION)
            s.blit(img, img.get_rect(center=rect.center))
        elif n in LADDERS:
            draw_lotus_marker(s, (x + CELL - 11, y + 11), GOLD, VERMILION)
        elif n in SNAKES:
            draw_ember_marker(s, (x + CELL - 11, y + 11))

    # 终点御印
    gc = (cell_center(SIZE)[0] - BOARD_X, cell_center(SIZE)[1] - BOARD_Y)
    pygame.draw.circle(s, (252, 236, 190), gc, 22)
    pygame.draw.circle(s, VERMILION, gc, 21, 2)
    pygame.draw.circle(s, GOLD_DARK, gc, 17, 1)
    img = fonts["seal"].render("今", True, VERMILION)
    s.blit(img, img.get_rect(center=gc))
    draw_corner_brackets(s, pygame.Rect(0, 0, BOARD_PX, BOARD_PX), GOLD_DARK, 14, 2)
    return s


def draw_lotus_marker(surf, center, outer, inner):
    x, y = center
    for dx, dy in ((-4, 0), (4, 0), (0, -4), (0, 4)):
        pygame.draw.circle(surf, outer, (x + dx, y + dy), 4)
    pygame.draw.circle(surf, inner, (x, y), 3)


def draw_ember_marker(surf, center):
    x, y = center
    pygame.draw.circle(surf, ASH_DARK, (x, y), 6)
    pygame.draw.circle(surf, ASH_LIGHT, (x, y), 4)
    pygame.draw.circle(surf, (236, 168, 92), (x - 1, y - 1), 2)


def draw_bridge(surf, p1, p2):
    """虹桥：带拱度与栏杆的朱漆金栏石拱桥。"""
    x1, y1 = p1
    x2, y2 = p2
    dx, dy = x2 - x1, y2 - y1
    dist = max(1.0, math.hypot(dx, dy))
    px, py = -dy / dist, dx / dist
    if py > 0:
        px, py = -px, -py
    arch = min(26.0, dist * 0.10)
    ctrl = ((x1 + x2) / 2 + px * arch, (y1 + y2) / 2 + py * arch)
    steps = max(16, int(dist / 5))
    pts = quad_points(p1, ctrl, p2, steps)
    ipts = [ipt(p) for p in pts]

    # 投影
    shadow = [(x + 2, y + 3) for x, y in ipts]
    pygame.draw.lines(surf, (*ASH_DARK, 55), False, shadow, 12)
    # 桥身：朱红底 + 金边桥面
    pygame.draw.lines(surf, (*BRIDGE_DARK, 235), False, ipts, 10)
    pygame.draw.lines(surf, (*BRIDGE_LIGHT, 230), False, ipts, 4)
    # 两侧栏杆
    for off in (-7.0, 7.0):
        rail = [(x + px * off, y + py * off) for x, y in pts]
        pygame.draw.lines(surf, (*GOLD_DARK, 235), False, ipt(rail), 3)
        pygame.draw.lines(surf, (*GOLD_LIGHT, 235), False, ipt(rail), 1)
    # 望柱与柱头
    posts = max(3, int(dist / 34))
    for k in range(posts + 1):
        t = k / posts
        u = 1 - t
        cx = u * u * x1 + 2 * u * t * ctrl[0] + t * t * x2
        cy = u * u * y1 + 2 * u * t * ctrl[1] + t * t * y2
        for off in (-7.0, 7.0):
            ex, ey = int(cx + px * off), int(cy + py * off)
            pygame.draw.circle(surf, (*GOLD_LIGHT, 245), (ex, ey), 2)
    # 桥头莲座
    for end in (p1, p2):
        pygame.draw.circle(surf, (*GOLD_DARK, 245), ipt(end), 7)
        pygame.draw.circle(surf, (*GOLD_LIGHT, 245), ipt(end), 5)
        pygame.draw.circle(surf, (*VERMILION, 245), ipt(end), 2)


def draw_ruin(surf, head, tail):
    """劫难：一缕飘向过去的松烟与余烬，尾端为残垣断石。"""
    x1, y1 = head
    x2, y2 = tail
    dx, dy = x2 - x1, y2 - y1
    dist = max(1.0, math.hypot(dx, dy))
    px, py = -dy / dist, dx / dist
    if py > 0:
        px, py = -px, -py
    bend = min(20.0, dist * 0.08)
    ctrl = ((x1 + x2) / 2 + px * bend, (y1 + y2) / 2 + py * bend)
    steps = max(16, int(dist / 5))
    pts = quad_points(head, ctrl, tail, steps)
    ipts = [ipt(p) for p in pts]

    pygame.draw.lines(surf, (*ASH_DARK, 165), False, [(x + 2, y + 2) for x, y in ipts], 11)
    pygame.draw.lines(surf, (*ASH_DARK, 215), False, ipts, 8)
    pygame.draw.lines(surf, (*ASH_LIGHT, 215), False, ipts, 4)
    pygame.draw.lines(surf, (226, 168, 118, 170), False, ipts, 1)
    # 余烬星点
    for k in (0.22, 0.44, 0.68, 0.86):
        p = pts[int(k * steps)]
        pygame.draw.circle(surf, (232, 146, 72, 190), ipt(p), 2)
    # 起点残垣石堆
    pygame.draw.circle(surf, (*ASH_DARK, 235), ipt(head), 10)
    pygame.draw.rect(surf, (*(150, 140, 128), 220),
                     (int(x1 - 8), int(y1 - 7), 9, 7), border_radius=1)
    pygame.draw.rect(surf, (*(124, 112, 102), 220),
                     (int(x1 + 1), int(y1 - 3), 8, 8), border_radius=1)
    pygame.draw.circle(surf, (236, 124, 62, 245), (int(x1 + px * 6), int(y1 + py * 6)), 3)
    # 指向退却方向的箭镞
    ang = math.atan2(dy, dx)
    for side in (-0.55, 0.55):
        ax = tail[0] + math.cos(ang + math.pi + side) * 10
        ay = tail[1] + math.sin(ang + math.pi + side) * 10
        pygame.draw.line(surf, (*ASH_LIGHT, 210), ipt(tail), ipt((ax, ay)), 2)


# ---------------------------------------------------------------- 绘制：棋子 / 骰子

def token_points(players):
    """每个玩家棋子的静态位置（同格自动错开）。"""
    by_pos = {}
    for idx, p in enumerate(players):
        by_pos.setdefault(p.pos, []).append(idx)
    pts = {}
    for pos, idxs in by_pos.items():
        if pos == 0:
            for idx in idxs:
                pts[idx] = start_token_pos(idx)
            continue
        cx, cy = cell_center(pos)
        if len(idxs) == 1:
            pts[idxs[0]] = (cx, cy)
        else:
            for k, idx in enumerate(idxs):
                ox, oy = TOKEN_OFFSETS[k % 4]
                pts[idx] = (cx + ox, cy + oy)
    return pts


def draw_token(surf, player, pt, marker_font):
    """玉质棋子：投影 + 鎏金包边 + 高光 + 字母徽记。"""
    x, y = ipt(pt)
    pygame.draw.ellipse(surf, (44, 34, 26, 90),
                        (x - 14, y - 9, 28, 24))
    pygame.draw.circle(surf, GOLD_DARK, (x, y), 15)
    pygame.draw.circle(surf, GOLD_LIGHT, (x, y), 14)
    pygame.draw.circle(surf, blend(player.color, (20, 20, 20), 0.18), (x, y), 12)
    pygame.draw.circle(surf, player.color, (x, y), 11)
    pygame.draw.circle(surf, blend(player.color, (255, 250, 235), 0.35),
                       (x - 3, y - 3), 6)
    pygame.draw.arc(surf, (255, 250, 235), (x - 10, y - 10, 20, 20),
                    195, 275, 2)
    img = marker_font.render(player.marker, True, (255, 250, 240))
    surf.blit(img, img.get_rect(center=(x, y + 1)))


def draw_die(surf, rect, value, rolling=False):
    """象牙骰：一至四点为朱砂红（中式骰子传统），其余为松烟墨点。"""
    shadow = pygame.Surface((rect.w + 6, rect.h + 6), pygame.SRCALPHA)
    pygame.draw.rect(shadow, (20, 16, 12, 75),
                     (2, 2, rect.w, rect.h), border_radius=12)
    surf.blit(shadow, (rect.x, rect.y))
    pygame.draw.rect(surf, (250, 243, 224), rect, border_radius=12)
    pygame.draw.rect(surf, GOLD_DARK, rect, 2, border_radius=12)
    pygame.draw.rect(surf, (255, 252, 240), rect.inflate(-8, -8), 1, border_radius=9)
    if rolling:
        pygame.draw.rect(surf, (255, 238, 200), rect.inflate(-6, -6), 2, border_radius=9)
    cx, cy = rect.center
    r = int(rect.width * 0.088)
    off = rect.width * 0.22
    pip_color = VERMILION if value in (1, 4) else (52, 46, 40)
    for gx, gy in PIP_MAP[value]:
        center = (int(cx + gx * off), int(cy + gy * off))
        radius = r + 1 if value == 1 else r
        pygame.draw.circle(surf, blend(pip_color, (255, 255, 255), 0.45),
                           (center[0] + 1, center[1] + 1), radius)
        pygame.draw.circle(surf, pip_color, center, radius)


# ---------------------------------------------------------------- 游戏对象

class Player:
    def __init__(self, name, color, marker, bot):
        self.name = name
        self.color = color
        self.marker = marker
        self.bot = bot
        self.pos = 0


class Game:
    """状态机：idle -> rolling -> moving / card -> transport -> settle -> ..."""

    def __init__(self, players):
        self.players = players
        self.turn = 0
        self.round = 1
        self.state = "idle"
        self.timer = 0.0
        self.roll_total = 0.0
        self.dice_face = 1
        self.pending_roll = 0
        self.waypoints = []
        self.path_pos = 0.0
        self.moving_to = 0
        self.transport_dest = 0
        self.tp = 0.0
        self.tp_dur = 1
        self.quiz_on_landing = True
        self.card = None
        self.after = None
        self.quiz = None
        self.quiz_cell = 0
        self.msg = "按空格或点击按钮掷骰子"
        self.log = []
        self.winner = None
        self.correct = 0
        self.answered = 0
        self.event_count = 0
        self.log_line(f"游戏开始，{players[0].name} 先行")

    def cur(self):
        return self.players[self.turn]

    def set_msg(self, text):
        self.msg = text

    def log_line(self, text):
        self.log.append(text)
        if len(self.log) > 60:
            del self.log[0]

    # ---- 卡片与问答 ----

    def enter_card(self, title, body, after):
        self.card = (title, body)
        self.after = after
        self.state = "card"
        self.timer = 0.0

    def close_card(self):
        if self.state != "card":
            return
        action = self.after
        self.card = None
        self.after = None
        if action[0] == "transport":
            self.begin_transport(action[1])
        elif action[0] == "move3":
            self.begin_bonus_move(action[1])
        elif action[0] == "finish_turn":
            self.finish_turn_progress()
        elif action[0] == "gameover":
            self.state = "gameover"
        else:
            self.finish_turn_progress()  # 防御性兜底，当前调用点均不会走到

    def enter_quiz(self, cell):
        self.quiz = QUESTIONS[cell]
        self.quiz_cell = cell
        self.state = "quiz"
        self.timer = 0.0

    def answer_quiz(self, idx):
        if self.state != "quiz":
            return
        p = self.cur()
        options, correct, explain = self.quiz[1], self.quiz[2], self.quiz[3]
        self.answered += 1
        if idx == correct:
            self.correct += 1
            self.log_line(f"问答：{p.name} 答对，+3 格")
            target = min(self.quiz_cell + 3, SIZE)
            self.enter_card(
                "答对了！前进 3 格",
                f"正确答案：{options[correct]}。{explain}知识就是力量，前进 3 格！",
                ("move3", target))
        else:
            self.log_line(f"问答：{p.name} 答错，原地休息")
            self.enter_card(
                "答错了，再想想",
                f"正确答案：{options[correct]}。{explain}",
                ("finish_turn",))
        self.quiz = None

    # ---- 流转 ----

    def try_roll(self):
        if self.state == "idle" and not self.cur().bot:
            self.start_roll()

    def start_roll(self):
        self.pending_roll = random.randint(1, 6)
        self.dice_face = random.randint(1, 6)
        self.state = "rolling"
        self.timer = 0.0
        self.roll_total = 0.0

    def update(self, dt):
        if self.state == "idle":
            if self.cur().bot:
                self.timer += dt
                if self.timer >= BOT_THINK_MS:
                    self.start_roll()
        elif self.state == "rolling":
            self.roll_total += dt
            self.timer += dt
            if self.timer >= FLICKER_MS:
                self.timer -= FLICKER_MS
                self.dice_face = random.randint(1, 6)
            if self.roll_total >= ROLL_ANIM_MS:
                self.dice_face = self.pending_roll
                self.begin_move()
        elif self.state == "moving":
            segs = max(1, len(self.waypoints) - 1)
            self.path_pos += HOP_CPS * dt / 1000.0
            if self.path_pos >= segs:
                self.path_pos = float(segs)
                self.finish_move()
        elif self.state == "transport":
            self.tp += dt
            if self.tp >= self.tp_dur:
                self.tp = self.tp_dur
                self.finish_transport()
        elif self.state == "pause":
            self.timer += dt
            if self.timer >= PAUSE_MS:
                if self.pending_roll == 6:
                    # 与终端版规则一致：掷出 6 点，即使冲过终点也奖励再掷
                    self.set_msg(f"{self.cur().name} 掷出 6 点，奖励再掷一次！")
                    self.state = "idle"
                    self.timer = 0.0
                else:
                    self.next_turn()
        elif self.state == "card":
            if self.cur().bot:
                self.timer += dt
                if self.timer >= BOT_CARD_MS:
                    self.close_card()
        elif self.state == "quiz":
            if self.cur().bot:
                self.timer += dt
                if self.timer >= BOT_QUIZ_MS:
                    correct = self.quiz[2]
                    if random.random() < BOT_QUIZ_SKILL:
                        self.answer_quiz(correct)
                    else:
                        wrong = [i for i in range(4) if i != correct]
                        self.answer_quiz(random.choice(wrong))

    def begin_move(self):
        p = self.cur()
        target = p.pos + self.pending_roll
        if target > SIZE:
            self.set_msg(f"{p.name} 掷出 {self.pending_roll} 点，冲过终点，原地不动")
            self.log_line(f"{p.name} 掷 {self.pending_roll} 点，冲过终点，不动")
            self.state = "pause"
            self.timer = 0.0
            return
        if p.pos == 0:
            start_pt = start_token_pos(self.turn)
        else:
            start_pt = cell_center(p.pos)
        self.waypoints = [start_pt] + [cell_center(k)
                                       for k in range(p.pos + 1, target + 1)]
        self.path_pos = 0.0
        self.moving_to = target
        self.quiz_on_landing = True
        self.state = "moving"
        self.set_msg(f"{p.name} 掷出 {self.pending_roll} 点")
        self.log_line(f"{p.name} 掷 {self.pending_roll} 点")

    def finish_move(self):
        p = self.cur()
        p.pos = self.moving_to
        self.log_line(f"{p.name} 走到第 {p.pos} 格")
        self.settle(allow_quiz=self.quiz_on_landing)

    def begin_transport(self, dest):
        p = self.cur()
        kind = "虹桥" if dest > p.pos else "劫难"
        self.log_line(f"{kind}：{p.pos} → {dest}")
        self.set_msg(f"{p.name} 触发{kind}：{p.pos} → {dest}")
        a = cell_center(p.pos)
        b = cell_center(dest)
        self.waypoints = [a, b]
        self.tp = 0.0
        dist = math.hypot(b[0] - a[0], b[1] - a[1])
        self.tp_dur = int(min(900.0, 240.0 + dist * 0.9))
        self.transport_dest = dest
        self.state = "transport"

    def finish_transport(self):
        self.cur().pos = self.transport_dest
        self.settle(allow_quiz=True)

    def begin_bonus_move(self, target):
        p = self.cur()
        if target <= p.pos:  # 保险：不会发生
            self.settle(allow_quiz=False)
            return
        self.waypoints = [cell_center(p.pos)] + [cell_center(k)
                                                 for k in range(p.pos + 1, target + 1)]
        self.path_pos = 0.0
        self.moving_to = target
        self.quiz_on_landing = False
        self.state = "moving"

    def settle(self, allow_quiz):
        """落定到某格后：判胜 -> 事件 -> 问答 -> 正常收尾。"""
        p = self.cur()
        cell = p.pos
        if cell == SIZE:
            self.winner = self.turn
            self.log_line(f"{p.name} 抵达今日圆明园，获胜！")
            self.set_msg(f"{p.name} 获胜！")
            self.enter_card("抵达今日圆明园",
                            WIN_BODY.format(name=p.name), ("gameover",))
            return
        if cell in TRANSPORT:
            title, body = EVENTS[cell]
            kind = "虹桥" if TRANSPORT[cell] > cell else "劫难"
            self.event_count += 1
            self.log_line(f"{p.name} 触发{kind}：{title}")
            self.set_msg(f"{p.name} 触发{kind}：{title}")
            self.enter_card(title, body, ("transport", TRANSPORT[cell]))
            return
        if cell in QUESTIONS and allow_quiz:
            self.log_line(f"{p.name} 落在问答格（第 {cell} 格）")
            self.set_msg(f"{p.name} 遇到知识问答！")
            self.enter_quiz(cell)
            return
        self.finish_turn_progress()

    def finish_turn_progress(self):
        p = self.cur()
        if self.pending_roll == 6 and p.pos != SIZE:
            self.set_msg(f"{p.name} 掷出 6 点，奖励再掷一次！")
            self.state = "idle"
            self.timer = 0.0
            return
        self.next_turn()

    def next_turn(self):
        self.turn = (self.turn + 1) % len(self.players)
        if self.turn == 0:
            self.round += 1
        self.state = "idle"
        self.timer = 0.0
        self.set_msg(f"轮到 {self.cur().name}")


# ---------------------------------------------------------------- 绘制：面板

def build_panel_base(fonts):
    """右侧御笺面板静态图层：纸纹、题头、印章、图例、分隔与提示。"""
    s = pygame.Surface((PANEL_RECT.w, PANEL_RECT.h))
    for y in range(PANEL_RECT.h):
        t = y / max(1, PANEL_RECT.h - 1)
        pygame.draw.line(s, blend(PARCHMENT, PARCHMENT_DEEP, t * 0.55),
                         (0, y), (PANEL_RECT.w, y))
    rng = random.Random(1725)
    grain = blend(PARCHMENT, (140, 120, 88), 0.10)
    for _ in range(120):
        x, y = rng.randrange(PANEL_RECT.w), rng.randrange(PANEL_RECT.h)
        pygame.draw.line(s, grain, (x, y),
                         (x + rng.randrange(5, 16), y), 1)
    pygame.draw.rect(s, GOLD, (0, 0, PANEL_RECT.w, PANEL_RECT.h), 2, border_radius=8)
    pygame.draw.rect(s, blend(GOLD, PARCHMENT, 0.4),
                     (5, 5, PANEL_RECT.w - 10, PANEL_RECT.h - 10), 1, border_radius=6)
    draw_corner_brackets(s, pygame.Rect(3, 3, PANEL_RECT.w - 6, PANEL_RECT.h - 6),
                         VERMILION, 12, 2)

    s.blit(fonts["title"].render("圆明园·时光之旅", True, VERMILION), (16, 12))
    draw_seal(s, pygame.Rect(232, 14, 26, 26), "御苑", fonts["seal"])
    s.blit(fonts["small"].render("YUANMINGYUAN · TIME JOURNEY", True, TEXT_DIM),
           (16, 48))
    draw_divider(s, 16, PANEL_RECT.w - 16, 74, GOLD)

    # 时代图例
    s.blit(fonts["small"].render("— 时代色带 —", True, TEXT_DIM), (16, 350))
    for i, (lo, hi, name, color) in enumerate(ERAS):
        cx = 16 + (i % 3) * 82
        cy = 368 + (i // 3) * 20
        pygame.draw.rect(s, color, (cx, cy + 1, 12, 12), border_radius=2)
        pygame.draw.rect(s, GOLD_DARK, (cx, cy + 1, 12, 12), 1, border_radius=2)
        s.blit(fonts["small"].render(name, True, TEXT_DIM), (cx + 16, cy - 1))

    # 符号图例
    pygame.draw.circle(s, GOLD, (22, 412), 5)
    pygame.draw.circle(s, VERMILION, (22, 412), 2)
    s.blit(fonts["small"].render("虹桥↑", True, TEXT_GOLD), (32, 405))
    pygame.draw.circle(s, ASH_LIGHT, (96, 412), 5)
    s.blit(fonts["small"].render("劫难↓", True, VERMILION), (106, 405))
    pygame.draw.circle(s, PARCHMENT, (174, 412), 6)
    pygame.draw.circle(s, GOLD, (174, 412), 6, 1)
    s.blit(fonts["small"].render("？答题", True, TEXT_GOLD), (184, 405))

    draw_divider(s, 16, PANEL_RECT.w - 16, 428, GOLD)
    s.blit(fonts["small"].render("— 玩家 —", True, TEXT_DIM), (16, 436))
    draw_divider(s, 16, PANEL_RECT.w - 16, 584, GOLD)
    s.blit(fonts["small"].render("— 战况 —", True, TEXT_DIM), (16, 590))
    s.blit(fonts["small"].render("空格=掷骰子  R=重开  ESC=退出", True, TEXT_DIM),
           (16, 676))
    return s


def draw_panel(surf, game, fonts):
    surf.blit(ART["panel"], (PANEL_RECT.x, PANEL_RECT.y))
    x = CONTENT_X
    cur = game.cur()

    surf.blit(fonts["small"].render(
        f"第 {game.round} 轮 · 答对 {game.correct}/{game.answered}", True, TEXT_DIM),
        (x, 96))

    banner = pygame.Rect(x, 112, 248, 36)
    pygame.draw.rect(surf, LACQUER, banner, border_radius=6)
    pygame.draw.rect(surf, GOLD_DARK, banner, 1, border_radius=6)
    pygame.draw.circle(surf, GOLD_LIGHT, (x + 18, banner.centery), 8)
    pygame.draw.circle(surf, cur.color, (x + 18, banner.centery), 6)
    tag = "（机器人）" if cur.bot else ""
    name_txt = fit_text(f"轮到 {cur.name}{tag}", fonts["normal"], 202)
    surf.blit(fonts["normal"].render(name_txt, True, PARCHMENT),
              (x + 34, banner.y + 9))

    era_name = era_of(cur.pos)[0] if cur.pos > 0 else "赐园起点"
    surf.blit(fonts["small"].render(f"时代：{era_name}", True, TEXT_GOLD), (x, 154))

    draw_die(surf, DICE_RECT, game.dice_face, rolling=(game.state == "rolling"))

    if game.state == "idle":
        label = "机器人思考中…" if cur.bot else "掷骰子（空格）"
    elif game.state == "rolling":
        label = "骰子滚动中…"
    elif game.state in ("moving", "transport"):
        label = "棋子移动中…"
    elif game.state == "pause":
        label = "稍等…"
    else:
        label = "比赛结束"
    can_roll = game.state == "idle" and not cur.bot
    hover = can_roll and ROLL_BUTTON_RECT.collidepoint(pygame.mouse.get_pos())
    btn_color = BUTTON_HOVER if hover else (BUTTON if can_roll else BUTTON_OFF)
    pygame.draw.rect(surf, blend(btn_color, LACQUER_DARK, 0.35),
                     ROLL_BUTTON_RECT.move(0, 3), border_radius=7)
    pygame.draw.rect(surf, btn_color, ROLL_BUTTON_RECT, border_radius=7)
    pygame.draw.rect(surf, GOLD_LIGHT if can_roll else GOLD_DARK,
                     ROLL_BUTTON_RECT, 1, border_radius=7)
    pygame.draw.line(surf, blend(btn_color, (255, 255, 255), 0.28),
                     (ROLL_BUTTON_RECT.x + 8, ROLL_BUTTON_RECT.y + 3),
                     (ROLL_BUTTON_RECT.right - 8, ROLL_BUTTON_RECT.y + 3), 1)
    img = fonts["normal"].render(label, True, (252, 244, 226) if can_roll
                                 else (236, 230, 216))
    surf.blit(img, img.get_rect(center=ROLL_BUTTON_RECT.center))

    msg_rect = pygame.Rect(x, 306, 248, 50)
    pygame.draw.rect(surf, PARCHMENT_ALT, msg_rect, border_radius=5)
    pygame.draw.rect(surf, blend(GOLD, PARCHMENT, 0.35), msg_rect, 1, border_radius=5)
    for k, seg in enumerate(wrap_text_px(game.msg, fonts["small"], 232)[:2]):
        surf.blit(fonts["small"].render(seg, True, VERMILION), (x + 8, 314 + k * 19))

    y = 470
    for p in game.players:
        row = pygame.Rect(x, y, 248, 28)
        pygame.draw.rect(surf, blend(PARCHMENT_ALT, PARCHMENT, 0.45),
                         row, border_radius=4)
        pygame.draw.rect(surf, blend(GOLD, PARCHMENT, 0.6),
                         row, 1, border_radius=4)
        pygame.draw.circle(surf, GOLD_DARK, (x + 13, y + 13), 7)
        pygame.draw.circle(surf, p.color, (x + 13, y + 13), 6)
        surf.blit(fonts["small"].render(fit_text(f"{p.marker} {p.name}",
                                                 fonts["small"], 74), True, INK),
                  (x + 25, y + 7))
        surf.blit(fonts["small"].render(f"第{p.pos}格", True, TEXT_DIM),
                  (x + 106, y + 7))
        bar = pygame.Rect(x + 166, y + 12, 72, 5)
        pygame.draw.rect(surf, PARCHMENT_DEEP, bar, border_radius=2)
        w = max(2, int(bar.width * p.pos / SIZE))
        pygame.draw.rect(surf, p.color, (bar.x, bar.y, w, bar.height),
                         border_radius=2)
        y += 30

    y = 624
    shown = 0
    for line in reversed(game.log):
        seg = fit_text(line, fonts["small"], 226)
        pygame.draw.circle(surf, GOLD_DARK, (x + 4, y + 6), 2)
        surf.blit(fonts["small"].render(seg, True, TEXT_DIM), (x + 12, y))
        y += 16
        shown += 1
        if shown >= 3:
            break


# ---------------------------------------------------------------- 绘制：卷轴弹窗

def draw_scroll_base(surf, rect, title, fonts, seal_text):
    """御苑卷轴：暗场、木轴、宣纸、金线与朱印题头。"""
    overlay = pygame.Surface((W, H), pygame.SRCALPHA)
    overlay.fill((18, 15, 12, 180))
    surf.blit(overlay, (0, 0))
    sh = pygame.Surface((rect.w + 14, rect.h + 14), pygame.SRCALPHA)
    pygame.draw.rect(sh, (0, 0, 0, 90), (7, 9, rect.w, rect.h), border_radius=6)
    surf.blit(sh, (rect.x - 3, rect.y - 3))

    for ry in (rect.y - 9, rect.bottom - 5):
        pygame.draw.rect(surf, LACQUER_DARK,
                         (rect.x - 16, ry, rect.w + 32, 14), border_radius=5)
        pygame.draw.rect(surf, GOLD_DARK,
                         (rect.x - 16, ry, rect.w + 32, 14), 1, border_radius=5)
        for ex in (rect.x - 22, rect.right + 8):
            pygame.draw.rect(surf, GOLD, (ex, ry - 2, 8, 18), border_radius=3)
            pygame.draw.rect(surf, GOLD_DARK, (ex, ry - 2, 8, 18), 1, border_radius=3)

    pygame.draw.rect(surf, CARD_BG, rect, border_radius=6)
    pygame.draw.rect(surf, CARD_BORDER, rect, 2, border_radius=6)
    pygame.draw.rect(surf, GOLD, rect.inflate(-9, -9), 1, border_radius=4)
    draw_corner_brackets(surf, rect.inflate(-6, -6), VERMILION, 14, 2)
    surf.blit(fonts["big"].render(title, True, CARD_TITLE),
              (rect.x + 26, rect.y + 18))
    draw_seal(surf, pygame.Rect(rect.right - 54, rect.y + 16, 28, 28),
              seal_text, fonts["seal"])
    draw_divider(surf, rect.x + 26, rect.right - 26, rect.y + 58, GOLD)


def draw_card(surf, fonts, title, body):
    rect = CARD_RECT
    draw_scroll_base(surf, rect, title, fonts, "史")
    draw_lotus_watermark(surf, rect.right - 76, rect.bottom - 58, 0.9)
    y = rect.y + 76
    for seg in wrap_text_px(body, fonts["normal"], rect.w - 56)[:6]:
        surf.blit(fonts["normal"].render(seg, True, CARD_TEXT),
                  (rect.x + 28, y))
        y += 27
    hint = fonts["small"].render("空格 / 点击 继续", True, CARD_DIM)
    pill = pygame.Rect(rect.right - hint.get_width() - 42, rect.bottom - 48,
                       hint.get_width() + 20, 26)
    pygame.draw.rect(surf, PARCHMENT_DEEP, pill, border_radius=13)
    pygame.draw.rect(surf, blend(GOLD, PARCHMENT, 0.4), pill, 1, border_radius=13)
    surf.blit(hint, (pill.x + 10, pill.y + 6))


def draw_quiz(surf, game, fonts):
    rect = QUIZ_RECT
    draw_scroll_base(surf, rect, "知识问答", fonts, "问")
    y = rect.y + 72
    for seg in wrap_text_px(game.quiz[0], fonts["normal"], rect.w - 56)[:2]:
        surf.blit(fonts["normal"].render(seg, True, CARD_TEXT),
                  (rect.x + 28, y))
        y += 26
    mouse = pygame.mouse.get_pos()
    for i, (opt, opt_rect) in enumerate(zip(game.quiz[1], QUIZ_OPTION_RECTS)):
        hover = opt_rect.collidepoint(mouse)
        pygame.draw.rect(surf, blend(PARCHMENT_DEEP, LACQUER_DARK, 0.2),
                         opt_rect.move(0, 2), border_radius=6)
        pygame.draw.rect(surf, (238, 225, 198) if hover else PARCHMENT_ALT,
                         opt_rect, border_radius=6)
        pygame.draw.rect(surf, VERMILION if hover else blend(GOLD, PARCHMENT, 0.25),
                         opt_rect, 2 if hover else 1, border_radius=6)
        badge = pygame.Rect(opt_rect.x + 10, opt_rect.y + 7, 30, 30)
        pygame.draw.circle(surf, VERMILION if hover else GOLD_DARK,
                           badge.center, 14)
        bimg = fonts["small"].render("ABCD"[i], True, (252, 244, 226))
        surf.blit(bimg, bimg.get_rect(center=badge.center))
        surf.blit(fonts["normal"].render(opt, True, CARD_TEXT),
                  (opt_rect.x + 52, opt_rect.y + 11))
    hint = fonts["small"].render("按 1~4（或 A~D）或点击选项作答", True, CARD_DIM)
    surf.blit(hint, (rect.x + 28, rect.bottom - 30))


def draw_gameover(surf, game, fonts):
    overlay = pygame.Surface((W, H), pygame.SRCALPHA)
    overlay.fill((16, 13, 11, 185))
    surf.blit(overlay, (0, 0))
    rect = pygame.Rect(W // 2 - 260, H // 2 - 170, 520, 340)
    rays = pygame.Surface((W, H), pygame.SRCALPHA)
    cx, cy = rect.center
    for k in range(24):
        a = k * math.pi / 12
        p1 = (cx + math.cos(a) * 165, cy + math.sin(a) * 165)
        p2 = (cx + math.cos(a) * 360, cy + math.sin(a) * 360)
        pygame.draw.line(rays, (232, 196, 120, 22), ipt(p1), ipt(p2), 6)
    surf.blit(rays, (0, 0))
    pygame.draw.rect(surf, blend(LACQUER_DARK, BG, 0.4),
                     rect.move(6, 8), border_radius=8)
    pygame.draw.rect(surf, LACQUER_DARK, rect, border_radius=8)
    pygame.draw.rect(surf, LACQUER, rect.inflate(-8, -8), border_radius=6)
    pygame.draw.rect(surf, GOLD, rect, 2, border_radius=8)
    pygame.draw.rect(surf, GOLD_DARK, rect.inflate(-14, -14), 1, border_radius=5)
    draw_corner_brackets(surf, rect.inflate(-6, -6), GOLD_LIGHT, 24, 2)

    winner = game.players[game.winner]
    img = fonts["huge"].render("抵达今日圆明园！", True, GOLD_LIGHT)
    surf.blit(img, img.get_rect(center=(W // 2, rect.y + 78)))
    draw_divider(surf, rect.x + 60, rect.right - 60, rect.y + 126, GOLD)
    draw_seal(surf, pygame.Rect(W // 2 - 110, rect.y + 148, 30, 30),
              "胜", fonts["seal"])
    img = fonts["big"].render(f"胜者：{winner.name}", True, PARCHMENT)
    surf.blit(img, img.get_rect(center=(W // 2 + 18, rect.y + 164)))
    img = fonts["normal"].render(
        f"答对 {game.correct}/{game.answered} 题 · 触发事件 {game.event_count} 次",
        True, GOLD_LIGHT)
    surf.blit(img, img.get_rect(center=(W // 2, rect.y + 228)))
    img = fonts["small"].render("铭记历史，守护文明  ·  按 R 再来一局，按 ESC 退出",
                                True, blend(PARCHMENT, LACQUER, 0.25))
    surf.blit(img, img.get_rect(center=(W // 2, rect.y + 286)))


def mover_point(game):
    if game.state == "moving":
        i = min(int(game.path_pos), len(game.waypoints) - 2)
        t = game.path_pos - i
        return lerp(game.waypoints[i], game.waypoints[i + 1], t)
    if game.state == "transport":
        t = game.tp / max(1, game.tp_dur)
        t = t * (2 - t)  # ease-out
        return lerp(game.waypoints[0], game.waypoints[1], t)
    return None


def render_frame(surf, game, fonts):
    ensure_art(fonts)
    surf.blit(ART["bg"], (0, 0))
    surf.blit(ART["board"], (BOARD_X, BOARD_Y))
    pts = token_points(game.players)
    mover = None
    if game.state in ("moving", "transport"):
        mp = mover_point(game)
        if mp is not None:
            mover = game.turn
            pts[mover] = mp
    # 当前行动棋子柔和金环提示
    if game.state == "idle":
        pulse = 0.5 + 0.5 * math.sin(pygame.time.get_ticks() / 320.0)
        ring = blend(GOLD, GOLD_LIGHT, pulse)
        cx, cy = ipt(pts[game.turn])
        pygame.draw.circle(surf, ring, (cx, cy), 18 + int(pulse * 2), 1)
    for idx, p in enumerate(game.players):
        if idx != mover:
            draw_token(surf, p, pts[idx], fonts["marker"])
    if mover is not None:
        draw_token(surf, game.players[mover], pts[mover], fonts["marker"])
    draw_panel(surf, game, fonts)
    if game.state == "card":
        draw_card(surf, fonts, game.card[0], game.card[1])
    elif game.state == "quiz":
        draw_quiz(surf, game, fonts)
    elif game.state == "gameover":
        draw_gameover(surf, game, fonts)


# ---------------------------------------------------------------- 模式选择

MODES = [
    ("1", "双人对战", "2 名真人轮流答题行进"),
    ("2", "三人对战", "3 名真人"),
    ("3", "四人对战", "4 名真人"),
    ("4", "人机对战", "你 + 1 个机器人"),
    ("5", "机器人表演赛", "4 个机器人自动对战"),
]

SPECS = {
    "1": [("玩家1", False), ("玩家2", False)],
    "2": [("玩家1", False), ("玩家2", False), ("玩家3", False)],
    "3": [("玩家1", False), ("玩家2", False), ("玩家3", False), ("玩家4", False)],
    "4": [("你", False), ("机器人", True)],
    "5": [("机器人A", True), ("机器人B", True), ("机器人C", True), ("机器人D", True)],
}

MODE_KEYS = {
    "1": [pygame.K_1, pygame.K_KP1],
    "2": [pygame.K_2, pygame.K_KP2],
    "3": [pygame.K_3, pygame.K_KP3],
    "4": [pygame.K_4, pygame.K_KP4],
    "5": [pygame.K_5, pygame.K_KP5],
}


def make_roster(key):
    return [Player(name, PLAYER_COLORS[i], "ABCD"[i], bot)
            for i, (name, bot) in enumerate(SPECS[key])]


def run_setup(surf, fonts):
    """模式选择界面，返回选中的玩家名单。"""
    ensure_art(fonts)
    clock = pygame.time.Clock()
    rows = []
    for i, (key, name, desc) in enumerate(MODES):
        rows.append((pygame.Rect(270, 300 + i * 64, 420, 52), key, name, desc))
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit(0)
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit(0)
                for rect, key, name, desc in rows:
                    if event.key in MODE_KEYS[key]:
                        return make_roster(key)
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for rect, key, name, desc in rows:
                    if rect.collidepoint(event.pos):
                        return make_roster(key)

        mouse = pygame.mouse.get_pos()
        surf.blit(ART["setup"], (0, 0))

        # 题名与朱印
        title = "圆明园 · 时光之旅"
        img = fonts["huge"].render(title, True, blend(GOLD_LIGHT, PARCHMENT, 0.35))
        surf.blit(img, img.get_rect(center=(W // 2 + 2, 92)))
        img = fonts["huge"].render(title, True, VERMILION)
        surf.blit(img, img.get_rect(center=(W // 2, 90)))
        draw_seal(surf, pygame.Rect(W // 2 + 264, 64, 32, 32), "圆明", fonts["seal"])
        draw_divider(surf, 270, 690, 132, GOLD)
        sub = fonts["normal"].render("蛇棋玩法 × 圆明园历史科普 —— 择一模式，共赴三百年时光",
                                     True, INK_SOFT)
        surf.blit(sub, sub.get_rect(center=(W // 2, 156)))

        # 规则宣笺
        rule_box = pygame.Rect(206, 180, 548, 106)
        pygame.draw.rect(surf, blend(PARCHMENT, (255, 252, 240), 0.5),
                         rule_box, border_radius=6)
        pygame.draw.rect(surf, blend(GOLD, PARCHMENT, 0.3),
                         rule_box, 1, border_radius=6)
        draw_corner_brackets(surf, rule_box, GOLD_DARK, 10, 1)
        rules = [
            "· 沿三百年时光之路前进，先恰好抵达第 100 格“今日圆明园”者获胜",
            "· 踩到虹桥：前进，并读到一段园林佳话；踩到劫难：后退",
            "· 踩到 ？问答格：答对前进 3 格，答错原地不动",
            "· 掷出 6 点奖励再掷一次",
        ]
        for i, line in enumerate(rules):
            img = fonts["small"].render(line, True, INK_SOFT)
            surf.blit(img, (rule_box.x + 20, rule_box.y + 14 + i * 22))

        for rect, key, name, desc in rows:
            hover = rect.collidepoint(mouse)
            if hover:
                pygame.draw.rect(surf, blend(LACQUER_DARK, PARCHMENT, 0.15),
                                 rect.move(0, 3), border_radius=7)
            pygame.draw.rect(surf, (250, 243, 224) if hover else (243, 235, 214),
                             rect, border_radius=7)
            pygame.draw.rect(surf, VERMILION if hover else GOLD_DARK,
                             rect, 2 if hover else 1, border_radius=7)
            pygame.draw.rect(surf, VERMILION if hover else GOLD,
                             (rect.x, rect.y + 6, 4, rect.height - 12),
                             border_radius=2)
            badge = pygame.Rect(rect.x + 14, rect.y + 8, 36, 36)
            pygame.draw.rect(surf, VERMILION if hover else LACQUER,
                             badge, border_radius=5)
            pygame.draw.rect(surf, GOLD_LIGHT, badge, 1, border_radius=5)
            bimg = fonts["big"].render(key, True, PARCHMENT)
            surf.blit(bimg, bimg.get_rect(center=badge.center))
            surf.blit(fonts["big"].render(name, True,
                                          VERMILION if hover else INK),
                      (rect.x + 64, rect.y + 13))
            surf.blit(fonts["small"].render(desc, True, TEXT_DIM),
                      (rect.x + 232, rect.y + 19))
            if hover:
                arrow = fonts["normal"].render("▸", True, VERMILION)
                surf.blit(arrow, (rect.right - 28, rect.y + 14))

        hint = fonts["small"].render("按数字键 1~5 或点击选择 · ESC 退出", True, TEXT_DIM)
        surf.blit(hint, hint.get_rect(center=(W // 2, 646)))
        pygame.display.flip()
        clock.tick(60)


# ---------------------------------------------------------------- 主循环

def run_game(surf, game, fonts, clock):
    while True:
        dt = clock.tick(60)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return "quit"
                if event.key == pygame.K_r:
                    return "restart"
                if game.state == "idle" and event.key == pygame.K_SPACE:
                    game.try_roll()
                elif game.state == "card" and event.key == pygame.K_SPACE:
                    game.close_card()
                elif game.state == "quiz" and event.key in QUIZ_KEYS:
                    game.answer_quiz(QUIZ_KEYS[event.key])
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if game.state == "quiz":
                    for i, opt_rect in enumerate(QUIZ_OPTION_RECTS):
                        if opt_rect.collidepoint(event.pos):
                            game.answer_quiz(i)
                            break
                elif game.state == "card":
                    game.close_card()
                elif game.state == "idle" and ROLL_BUTTON_RECT.collidepoint(event.pos):
                    game.try_roll()
        game.update(dt)
        render_frame(surf, game, fonts)
        pygame.display.flip()


def main():
    # 设置临时目录环境变量，避免打包后的权限问题
    import os
    import tempfile
    
    # 确保使用用户临时目录
    if 'TEMP' not in os.environ:
        temp_dir = tempfile.gettempdir()
        os.environ['TEMP'] = temp_dir
        os.environ['TMP'] = temp_dir
    
    pygame.init()
    surf = pygame.display.set_mode((W, H))
    pygame.display.set_caption("圆明园·时光之旅 —— 蛇棋科普游戏")
    fonts = load_fonts()
    clock = pygame.time.Clock()
    while True:
        roster = run_setup(surf, fonts)
        game = Game(roster)
        if run_game(surf, game, fonts, clock) == "quit":
            break
    pygame.quit()


# ---------------------------------------------------------------- 自检

def selftest():
    """无窗口自检：虚拟显示下跑完整对局，验证逻辑与渲染不崩溃。"""
    os.environ["SDL_VIDEODRIVER"] = "dummy"
    pygame.init()
    surf = pygame.display.set_mode((W, H))
    fonts = load_fonts()
    ok = True
    for key in ("5", "4", "2"):
        game = Game(make_roster(key))
        steps = 0
        while game.state != "gameover" and steps < 80000:
            st = game.state
            if st == "idle":
                if not game.cur().bot:
                    game.start_roll()  # 自检中替真人掷骰子
                else:
                    game.update(16)
            elif st == "card":
                game.close_card()
            elif st == "quiz":
                game.answer_quiz(random.randrange(4))
            else:
                game.update(16)
            render_frame(surf, game, fonts)
            steps += 1
        if game.state == "gameover":
            w = game.players[game.winner]
            print(f"  模式{key}: OK，{steps} 帧后分出胜负，胜者 {w.name}，"
                  f"共 {game.round} 轮，答对 {game.correct}/{game.answered} 题，"
                  f"触发事件 {game.event_count} 次")
        else:
            print(f"  模式{key}: FAIL，80000 帧未分出胜负")
            ok = False
    pygame.quit()
    print("SELFTEST", "OK" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        sys.exit(selftest())
    main()
