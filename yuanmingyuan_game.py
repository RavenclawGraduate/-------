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
    (1, 12, "康熙赐园", (238, 227, 202)),
    (13, 26, "雍正御园", (232, 218, 193)),
    (27, 58, "乾隆鼎盛", (246, 237, 208)),
    (59, 66, "嘉道中衰", (222, 212, 197)),
    (67, 84, "庚申劫难", (213, 197, 191)),
    (85, 100, "涅槃新生", (223, 233, 214)),
]

WIN_BODY = ("恭喜 {name}！从 1707 年的赐园起点，走到今天的遗址公园，"
            "你走完了圆明园近三百年的时光之旅。雨果曾写道："
            "“在世界的某个角落，有一个世界奇迹。这个奇迹叫圆明园。”"
            "铭记历史，守护文明。")


def era_of(cell):
    for lo, hi, name, color in ERAS:
        if lo <= cell <= hi:
            return name, color
    return "时光之路", (246, 241, 224)


# ---------------------------------------------------------------- 尺寸布局

CELL = 64
BOARD_PX = CELL * 10
BOARD_X, BOARD_Y = 24, 24
FOOT_Y = BOARD_Y + BOARD_PX
PANEL_X = BOARD_X + BOARD_PX + 20
W, H = 960, 720

DICE_RECT = pygame.Rect(PANEL_X, 160, 84, 84)
ROLL_BUTTON_RECT = pygame.Rect(PANEL_X, 256, 180, 42)
CARD_RECT = pygame.Rect(190, 170, 580, 320)
QUIZ_RECT = pygame.Rect(190, 140, 580, 400)
QUIZ_OPTION_RECTS = [pygame.Rect(230, 292 + i * 56, 500, 46) for i in range(4)]

# ---------------------------------------------------------------- 颜色

BG = (38, 42, 50)
PANEL_BG = (28, 32, 38)
TEXT = (232, 232, 232)
TEXT_DIM = (150, 155, 165)
TEXT_GOLD = (250, 210, 90)
CELL_GOAL = (248, 202, 78)
GRID_LINE = (185, 175, 150)
FRAME = (74, 52, 30)
BRIDGE_DARK = (150, 54, 38)
BRIDGE_LIGHT = (210, 166, 88)
ASH_DARK = (72, 52, 46)
ASH_LIGHT = (172, 74, 52)
TOKEN_EDGE = (30, 30, 30)
BUTTON = (70, 130, 240)
BUTTON_OFF = (90, 96, 106)
PLAYER_COLORS = [(214, 64, 64), (64, 110, 214), (36, 150, 84), (236, 150, 36)]
CARD_BG = (250, 246, 235)
CARD_BORDER = (168, 60, 40)
CARD_TITLE = (150, 60, 40)
CARD_TEXT = (70, 60, 50)
CARD_DIM = (120, 110, 95)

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
    """中文字体加载：尝试多个中文字体，确保兼容性。"""
    # 优先级列表：微软雅黑 > 宋体 > 黑体
    font_candidates = [
        ('msyh.ttc', 'Microsoft YaHei'),
        ('msyhbd.ttc', 'Microsoft YaHei Bold'),
        ('simsun.ttc', 'SimSun'),
        ('simhei.ttf', 'SimHei'),
        ('simkai.ttf', 'KaiTi'),
        ('STZHONGS.TTF', 'STZhongsong'),
    ]
    
    def pick(size):
        font_path = None
        
        # 尝试查找字体文件
        for filename, fontname in font_candidates:
            font_path = find_font_file(filename)
            if font_path:
                break
        
        # 如果找到字体文件，使用它
        if font_path:
            try:
                return pygame.font.Font(font_path, size)
            except:
                pass
        
        # 兜底：使用 pygame 默认字体
        try:
            return pygame.font.Font(None, size)
        except:
            # 最后的兜底：创建一个最小化的字体对象
            return pygame.font.Font(None, 24)
    
    return {
        "huge": pick(46),
        "title": pick(30),
        "big": pick(24),
        "normal": pick(17),
        "small": pick(14),
        "cell": pick(13),
        "marker": pick(16),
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
    return (int(pt[0]), int(pt[1]))


def lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def wrap_text(text, width):
    return [text[i:i + width] for i in range(0, len(text), width)]


# ---------------------------------------------------------------- 绘制：棋盘

def draw_board(surf, num_font, marker_font):
    for n in range(1, SIZE + 1):
        i, col = cell_rc(n)
        x = BOARD_X + col * CELL
        y = BOARD_Y + (9 - i) * CELL
        if n == SIZE:
            color = CELL_GOAL
        else:
            color = era_of(n)[1]
        rect = pygame.Rect(x, y, CELL, CELL)
        pygame.draw.rect(surf, color, rect)
        pygame.draw.rect(surf, GRID_LINE, rect, 1)
        img = num_font.render(str(n), True, (90, 80, 60))
        surf.blit(img, (x + 4, y + 3))
        if n in QUESTIONS:
            img = marker_font.render("？", True, (150, 105, 30))
            surf.blit(img, img.get_rect(center=rect.center))
            pygame.draw.rect(surf, (176, 130, 44), rect, 2)
        elif n in LADDERS:
            pygame.draw.circle(surf, (206, 160, 80), (x + CELL - 8, y + 8), 4)
        elif n in SNAKES:
            pygame.draw.circle(surf, (150, 60, 45), (x + CELL - 8, y + 8), 4)

    for a, b in LADDERS.items():
        draw_bridge(surf, cell_center(a), cell_center(b))
    for a, b in SNAKES.items():
        draw_ruin(surf, cell_center(a), cell_center(b))

    pygame.draw.rect(surf, FRAME,
                     (BOARD_X - 4, BOARD_Y - 4, BOARD_PX + 8, BOARD_PX + 8), 4)


def draw_bridge(surf, p1, p2):
    """虹桥：连接佳话事件的朱红金桥（原梯子画法）。"""
    x1, y1 = p1
    x2, y2 = p2
    dx, dy = x2 - x1, y2 - y1
    dist = max(1.0, math.hypot(dx, dy))
    px, py = -dy / dist, dx / dist
    off = 7.0
    pygame.draw.line(surf, BRIDGE_DARK,
                     ipt((x1 + px * off, y1 + py * off)),
                     ipt((x2 + px * off, y2 + py * off)), 4)
    pygame.draw.line(surf, BRIDGE_DARK,
                     ipt((x1 - px * off, y1 - py * off)),
                     ipt((x2 - px * off, y2 - py * off)), 4)
    rungs = max(3, int(dist / 26))
    for k in range(1, rungs):
        t = k / rungs
        cx, cy = x1 + dx * t, y1 + dy * t
        pygame.draw.line(surf, BRIDGE_LIGHT,
                         ipt((cx + px * off, cy + py * off)),
                         ipt((cx - px * off, cy - py * off)), 3)


def draw_ruin(surf, head, tail):
    """劫难：飘向过去的暗红烟缕（原蛇画法）。"""
    x1, y1 = head
    x2, y2 = tail
    dx, dy = x2 - x1, y2 - y1
    dist = max(1.0, math.hypot(dx, dy))
    px, py = -dy / dist, dx / dist
    waves = max(1.0, dist / 90.0)
    amp = min(12.0, dist * 0.12)
    steps = max(8, int(dist / 6))
    pts = []
    for k in range(steps + 1):
        t = k / steps
        w = math.sin(t * math.pi * 2 * waves) * amp * math.sin(t * math.pi)
        pts.append(ipt((x1 + dx * t + px * w, y1 + dy * t + py * w)))
    pygame.draw.lines(surf, ASH_DARK, False, pts, 9)
    pygame.draw.lines(surf, ASH_LIGHT, False, pts, 5)
    pygame.draw.circle(surf, ASH_DARK, (int(x1), int(y1)), 10)
    pygame.draw.circle(surf, ASH_LIGHT, (int(x1), int(y1)), 7)
    pygame.draw.circle(surf, (255, 255, 255),
                       (int(x1 - dx / dist * 3 + px * 4),
                        int(y1 - dy / dist * 3 + py * 4)), 2)
    pygame.draw.circle(surf, (240, 140, 50),
                       (int(x1 + px * 9), int(y1 + py * 9)), 3)


def draw_footer(surf, small_font):
    pygame.draw.rect(surf, (30, 34, 40),
                     (BOARD_X - 4, FOOT_Y, BOARD_PX + 8, H - FOOT_Y - 8),
                     border_radius=6)
    surf.blit(small_font.render("起点 · 1707 康熙赐园", True, TEXT_DIM),
              (BOARD_X + BOARD_PX - 170, FOOT_Y + 16))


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
    x, y = ipt(pt)
    pygame.draw.circle(surf, TOKEN_EDGE, (x + 1, y + 2), 14)
    pygame.draw.circle(surf, player.color, (x, y), 13)
    pygame.draw.circle(surf, (255, 255, 255), (x, y), 13, 2)
    img = marker_font.render(player.marker, True, (255, 255, 255))
    surf.blit(img, img.get_rect(center=(x, y)))


def draw_die(surf, rect, value):
    pygame.draw.rect(surf, (255, 255, 255), rect, border_radius=12)
    pygame.draw.rect(surf, (120, 120, 120), rect, 2, border_radius=12)
    cx, cy = rect.center
    r = int(rect.width * 0.09)
    off = rect.width * 0.22
    for gx, gy in PIP_MAP[value]:
        pygame.draw.circle(surf, (40, 40, 40),
                           (int(cx + gx * off), int(cy + gy * off)), r)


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

def draw_panel(surf, game, fonts):
    pygame.draw.rect(surf, PANEL_BG,
                     (PANEL_X - 12, 14, W - (PANEL_X - 12) - 14, H - 28),
                     border_radius=10)
    x = PANEL_X

    surf.blit(fonts["title"].render("圆明园·时光之旅", True, TEXT_GOLD), (x, 28))
    surf.blit(fonts["small"].render("Yuanmingyuan Time Journey", True, TEXT_DIM),
              (x, 66))
    surf.blit(fonts["small"].render(
        f"第 {game.round} 轮 · 答对 {game.correct}/{game.answered}", True, TEXT_DIM),
        (x, 88))

    cur = game.cur()
    pygame.draw.circle(surf, cur.color, (x + 10, 119), 9)
    tag = "（机器人）" if cur.bot else ""
    surf.blit(fonts["normal"].render(f"轮到 {cur.name}{tag}", True, TEXT),
              (x + 28, 110))

    if cur.pos > 0:
        era_name, _ = era_of(cur.pos)
    else:
        era_name = "赐园起点"
    surf.blit(fonts["normal"].render(f"时代：{era_name}", True, TEXT_GOLD),
              (x, 136))

    draw_die(surf, DICE_RECT, game.dice_face)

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
    pygame.draw.rect(surf, BUTTON if can_roll else BUTTON_OFF,
                     ROLL_BUTTON_RECT, border_radius=8)
    img = fonts["normal"].render(label, True, (255, 255, 255))
    surf.blit(img, img.get_rect(center=ROLL_BUTTON_RECT.center))

    y = 314
    for seg in wrap_text(game.msg, 13)[:2]:
        surf.blit(fonts["normal"].render(seg, True, TEXT_GOLD), (x, y))
        y += 20

    for i, (lo, hi, name, color) in enumerate(ERAS):
        cx = x + (i % 3) * 84
        cy = 362 + (i // 3) * 20
        pygame.draw.circle(surf, color, (cx + 6, cy + 8), 6)
        surf.blit(fonts["small"].render(name, True, TEXT_DIM), (cx + 17, cy))

    surf.blit(fonts["small"].render("虹桥↑", True, BRIDGE_LIGHT), (x, 402))
    surf.blit(fonts["small"].render("劫难↓", True, (190, 90, 70)), (x + 62, 402))
    surf.blit(fonts["small"].render("？答题", True, TEXT_GOLD), (x + 124, 402))

    y = 424
    surf.blit(fonts["small"].render("—— 玩家 ——", True, TEXT_DIM), (x, y))
    y += 22
    for p in game.players:
        pygame.draw.circle(surf, p.color, (x + 9, y + 9), 8)
        surf.blit(fonts["normal"].render(
            f"{p.marker} {p.name}  第{p.pos}格", True, TEXT), (x + 24, y))
        y += 24

    y = 546
    surf.blit(fonts["small"].render("—— 战况 ——", True, TEXT_DIM), (x, y))
    y += 22
    shown = 0
    for line in reversed(game.log):
        for seg in wrap_text(line, 17):
            surf.blit(fonts["small"].render(seg, True, TEXT), (x, y))
            y += 19
            shown += 1
            if shown >= 6:
                break
        if shown >= 6:
            break

    surf.blit(fonts["small"].render("空格=掷骰子  R=重开  ESC=退出", True, TEXT_DIM),
              (x, H - 30))


def draw_card(surf, fonts, title, body):
    overlay = pygame.Surface((W, H), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 160))
    surf.blit(overlay, (0, 0))
    rect = CARD_RECT
    pygame.draw.rect(surf, CARD_BG, rect, border_radius=12)
    pygame.draw.rect(surf, CARD_BORDER, rect, 3, border_radius=12)
    surf.blit(fonts["big"].render(title, True, CARD_TITLE),
              (rect.x + 24, rect.y + 20))
    y = rect.y + 68
    for seg in wrap_text(body, 26)[:6]:
        surf.blit(fonts["normal"].render(seg, True, CARD_TEXT), (rect.x + 24, y))
        y += 24
    hint = fonts["small"].render("空格 / 点击 继续", True, CARD_DIM)
    surf.blit(hint, (rect.right - hint.get_width() - 24, rect.bottom - 34))


def draw_quiz(surf, game, fonts):
    overlay = pygame.Surface((W, H), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 160))
    surf.blit(overlay, (0, 0))
    rect = QUIZ_RECT
    pygame.draw.rect(surf, CARD_BG, rect, border_radius=12)
    pygame.draw.rect(surf, CARD_BORDER, rect, 3, border_radius=12)
    surf.blit(fonts["big"].render("知识问答", True, CARD_TITLE),
              (rect.x + 24, rect.y + 18))
    y = rect.y + 64
    for seg in wrap_text(game.quiz[0], 26)[:2]:
        surf.blit(fonts["normal"].render(seg, True, (60, 50, 40)), (rect.x + 24, y))
        y += 26
    mouse = pygame.mouse.get_pos()
    for i, (opt, opt_rect) in enumerate(zip(game.quiz[1], QUIZ_OPTION_RECTS)):
        hover = opt_rect.collidepoint(mouse)
        pygame.draw.rect(surf, (226, 214, 190) if hover else (240, 234, 220),
                         opt_rect, border_radius=8)
        pygame.draw.rect(surf, CARD_BORDER if hover else (200, 190, 170),
                         opt_rect, 2, border_radius=8)
        surf.blit(fonts["normal"].render(f"{'ABCD'[i]}. {opt}", True, CARD_TEXT),
                  (opt_rect.x + 16, opt_rect.y + 12))
    hint = fonts["small"].render("按 1~4（或 A~D）或点击选项作答", True, CARD_DIM)
    surf.blit(hint, (rect.x + 24, rect.bottom - 28))


def draw_gameover(surf, game, fonts):
    overlay = pygame.Surface((W, H), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 150))
    surf.blit(overlay, (0, 0))
    winner = game.players[game.winner]
    img = fonts["huge"].render("抵达今日圆明园！", True, TEXT_GOLD)
    surf.blit(img, img.get_rect(center=(W // 2, H // 2 - 70)))
    img = fonts["big"].render(f"胜者：{winner.name}", True, TEXT)
    surf.blit(img, img.get_rect(center=(W // 2, H // 2)))
    img = fonts["normal"].render(
        f"答对 {game.correct}/{game.answered} 题 · 触发事件 {game.event_count} 次",
        True, TEXT_GOLD)
    surf.blit(img, img.get_rect(center=(W // 2, H // 2 + 50)))
    img = fonts["normal"].render("按 R 再来一局，按 ESC 退出", True, TEXT_DIM)
    surf.blit(img, img.get_rect(center=(W // 2, H // 2 + 100)))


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
    surf.fill(BG)
    draw_footer(surf, fonts["small"])   # 先画页脚，棋盘边框压在其上更整齐
    draw_board(surf, fonts["cell"], fonts["marker"])
    pts = token_points(game.players)
    mover = None
    if game.state in ("moving", "transport"):
        mp = mover_point(game)
        if mp is not None:
            mover = game.turn
            pts[mover] = mp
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
        surf.fill(BG)
        img = fonts["huge"].render("圆明园 · 时光之旅", True, TEXT_GOLD)
        surf.blit(img, img.get_rect(center=(W // 2, 90)))
        sub = fonts["normal"].render("蛇棋玩法 × 圆明园历史科普 —— 选择模式开始游戏",
                                     True, TEXT)
        surf.blit(sub, sub.get_rect(center=(W // 2, 150)))
        rules = [
            "· 沿三百年时光之路前进，先恰好抵达第 100 格“今日圆明园”者获胜",
            "· 踩到虹桥：前进，并读到一段园林佳话；踩到劫难：后退",
            "· 踩到 ？问答格：答对前进 3 格，答错原地不动",
            "· 掷出 6 点奖励再掷一次",
        ]
        for i, line in enumerate(rules):
            img = fonts["small"].render(line, True, TEXT_DIM)
            surf.blit(img, img.get_rect(center=(W // 2, 185 + i * 20)))

        for rect, key, name, desc in rows:
            hover = rect.collidepoint(mouse)
            pygame.draw.rect(surf, (52, 60, 72) if hover else (40, 46, 56),
                             rect, border_radius=8)
            pygame.draw.rect(surf, (90, 100, 115), rect, 1, border_radius=8)
            surf.blit(fonts["normal"].render(f"[{key}] {name}", True, TEXT),
                      (rect.x + 16, rect.y + 14))
            surf.blit(fonts["small"].render(desc, True, TEXT_DIM),
                      (rect.x + 200, rect.y + 18))

        hint = fonts["small"].render("按数字键或点击选择，ESC 退出", True, TEXT_DIM)
        surf.blit(hint, hint.get_rect(center=(W // 2, 640)))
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
