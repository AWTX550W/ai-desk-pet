"""像素桌宠素材生成器 - 用 Pillow 程序化生成18种表情的像素机器人 PNG"""

import os
from PIL import Image, ImageDraw

from config import ASSETS_DIR, PET_STATES, AUTO_GENERATE_ASSETS


def _create_pixel_grid(size=128):
    """创建透明画布"""
    return Image.new("RGBA", (size, size), (0, 0, 0, 0))


def _draw_robot_body(draw, offset_x=0, offset_y=20):
    """绘制机器人身体（通用部分）：头+天线+身体+手臂+腿"""
    # 天线
    draw.rectangle([58 + offset_x, 4 + offset_y, 70 + offset_x, 20 + offset_y], fill=(120, 120, 140))
    draw.ellipse([60 + offset_x, 0 + offset_y, 68 + offset_x, 8 + offset_y], fill=(255, 80, 80))

    # 头部
    head_color = (220, 220, 230)
    draw.rectangle([24 + offset_x, 18 + offset_y, 104 + offset_x, 62 + offset_y], fill=head_color)
    draw.rectangle([28 + offset_x, 16 + offset_y, 100 + offset_x, 64 + offset_y], fill=head_color)

    # 身体
    body_color = (100, 140, 200)
    draw.rectangle([30 + offset_x, 64 + offset_y, 98 + offset_x, 102 + offset_y], fill=body_color)

    # 手臂
    arm_color = (100, 140, 200)
    draw.rectangle([12 + offset_x, 66 + offset_y, 28 + offset_x, 90 + offset_y], fill=arm_color)
    draw.rectangle([100 + offset_x, 66 + offset_y, 116 + offset_x, 90 + offset_y], fill=arm_color)

    # 腿
    leg_color = (80, 80, 100)
    draw.rectangle([38 + offset_x, 102 + offset_y, 54 + offset_x, 120 + offset_y], fill=leg_color)
    draw.rectangle([74 + offset_x, 102 + offset_y, 90 + offset_x, 120 + offset_y], fill=leg_color)


def _draw_happy_face(draw, offset_x=0, offset_y=20):
    """开心表情：弯弯笑眼+微笑+腮红"""
    eye_color = (50, 50, 60)
    draw.arc([36 + offset_x, 30 + offset_y, 52 + offset_x, 44 + offset_y], 200, 340, fill=eye_color, width=3)
    draw.arc([76 + offset_x, 30 + offset_y, 92 + offset_x, 44 + offset_y], 200, 340, fill=eye_color, width=3)
    draw.arc([44 + offset_x, 40 + offset_y, 84 + offset_x, 60 + offset_y], 10, 170, fill=eye_color, width=3)
    blush_color = (255, 150, 150, 120)
    draw.ellipse([30 + offset_x, 42 + offset_y, 44 + offset_x, 52 + offset_y], fill=blush_color)
    draw.ellipse([84 + offset_x, 42 + offset_y, 98 + offset_x, 52 + offset_y], fill=blush_color)


def _draw_normal_face(draw, offset_x=0, offset_y=20):
    """普通表情：圆眼+直线嘴"""
    eye_color = (50, 50, 60)
    draw.ellipse([38 + offset_x, 30 + offset_y, 48 + offset_x, 40 + offset_y], fill=eye_color)
    draw.ellipse([80 + offset_x, 30 + offset_y, 90 + offset_x, 40 + offset_y], fill=eye_color)
    draw.line([(50 + offset_x, 52 + offset_y), (78 + offset_x, 52 + offset_y)], fill=eye_color, width=2)


def _draw_sad_face(draw, offset_x=0, offset_y=20):
    """难过表情：下垂眉+倒弧嘴+泪珠"""
    eye_color = (50, 50, 60)
    draw.ellipse([38 + offset_x, 32 + offset_y, 48 + offset_x, 42 + offset_y], fill=eye_color)
    draw.ellipse([80 + offset_x, 32 + offset_y, 90 + offset_x, 42 + offset_y], fill=eye_color)
    draw.line([(36 + offset_x, 28 + offset_y), (48 + offset_x, 32 + offset_y)], fill=eye_color, width=2)
    draw.line([(92 + offset_x, 28 + offset_y), (80 + offset_x, 32 + offset_y)], fill=eye_color, width=2)
    draw.arc([48 + offset_x, 48 + offset_y, 80 + offset_x, 62 + offset_y], 190, 350, fill=eye_color, width=2)
    tear_color = (100, 180, 255)
    draw.ellipse([90 + offset_x, 38 + offset_y, 96 + offset_x, 50 + offset_y], fill=tear_color)


def _draw_rest_face(draw, offset_x=0, offset_y=20):
    """催休息表情：闭眼+Zzz+咖啡杯"""
    eye_color = (50, 50, 60)
    draw.arc([36 + offset_x, 34 + offset_y, 52 + offset_x, 42 + offset_y], 0, 180, fill=eye_color, width=2)
    draw.arc([76 + offset_x, 34 + offset_y, 92 + offset_x, 42 + offset_y], 0, 180, fill=eye_color, width=2)
    draw.ellipse([56 + offset_x, 44 + offset_y, 72 + offset_x, 56 + offset_y], fill=eye_color)
    zzz_color = (180, 180, 220)
    draw.text((96 + offset_x, 6 + offset_y), "Z", fill=zzz_color)
    draw.text((106 + offset_x, 0 + offset_y), "z", fill=zzz_color)
    cup_color = (160, 100, 60)
    draw.rectangle([2 + offset_x, 96 + offset_y, 22 + offset_x, 116 + offset_y], fill=cup_color)
    draw.rectangle([22 + offset_x, 100 + offset_y, 28 + offset_x, 112 + offset_y], fill=cup_color)
    steam_color = (200, 200, 200)
    draw.arc([6 + offset_x, 86 + offset_y, 14 + offset_x, 96 + offset_y], 0, 180, fill=steam_color, width=1)
    draw.arc([10 + offset_x, 80 + offset_y, 18 + offset_x, 90 + offset_y], 0, 180, fill=steam_color, width=1)


def _draw_angry_face(draw, offset_x=0, offset_y=20):
    """生气表情：怒眉+皱眉+倒三角嘴+头顶怒气符号"""
    eye_color = (50, 50, 60)
    # 怒眉（内八字斜线）
    draw.line([(36 + offset_x, 26 + offset_y), (50 + offset_x, 32 + offset_y)], fill=(220, 50, 50), width=3)
    draw.line([(92 + offset_x, 26 + offset_y), (78 + offset_x, 32 + offset_y)], fill=(220, 50, 50), width=3)

    # 眼睛（小圆怒目）
    draw.ellipse([38 + offset_x, 32 + offset_y, 48 + offset_x, 42 + offset_y], fill=eye_color)
    draw.ellipse([80 + offset_x, 32 + offset_y, 90 + offset_x, 42 + offset_y], fill=eye_color)

    # 嘴巴（倒三角 / 咬牙）
    draw.polygon([
        (48 + offset_x, 48 + offset_y),
        (80 + offset_x, 48 + offset_y),
        (70 + offset_x, 58 + offset_y),
        (58 + offset_x, 58 + offset_y),
    ], fill=eye_color)

    # 头顶怒气符号（十字怒气）
    angry_color = (255, 80, 80)
    draw.line([(6 + offset_x, 10 + offset_y), (18 + offset_x, 10 + offset_y)], fill=angry_color, width=2)
    draw.line([(12 + offset_x, 4 + offset_y), (12 + offset_x, 16 + offset_y)], fill=angry_color, width=2)

    # 身体变红
    draw.rectangle([30 + offset_x, 64 + offset_y, 98 + offset_x, 102 + offset_y], fill=(200, 100, 100))


def _draw_lonely_face(draw, offset_x=0, offset_y=20):
    """孤单表情：望向一侧+小嘴+泪+暗色身体+等待动画"""
    eye_color = (50, 50, 60)
    # 眼睛（看向左边，偏移瞳孔）
    draw.ellipse([36 + offset_x, 30 + offset_y, 50 + offset_x, 42 + offset_y], fill=(255, 255, 255))
    draw.ellipse([38 + offset_x, 32 + offset_y, 44 + offset_x, 40 + offset_y], fill=eye_color)  # 左偏瞳孔
    draw.ellipse([78 + offset_x, 30 + offset_y, 92 + offset_x, 42 + offset_y], fill=(255, 255, 255))
    draw.ellipse([80 + offset_x, 32 + offset_y, 86 + offset_x, 40 + offset_y], fill=eye_color)  # 左偏瞳孔

    # 嘴巴（小点，欲言又止）
    draw.ellipse([60 + offset_x, 50 + offset_y, 68 + offset_x, 56 + offset_y], fill=eye_color)

    # 泪珠
    tear_color = (100, 180, 255)
    draw.ellipse([28 + offset_x, 42 + offset_y, 34 + offset_x, 54 + offset_y], fill=tear_color)

    # 省略号（等待...）
    dot_color = (180, 180, 180)
    draw.ellipse([96 + offset_x, 100 + offset_y, 102 + offset_x, 106 + offset_y], fill=dot_color)
    draw.ellipse([106 + offset_x, 102 + offset_y, 112 + offset_x, 108 + offset_y], fill=dot_color)
    draw.ellipse([116 + offset_x, 104 + offset_y, 122 + offset_x, 110 + offset_y], fill=dot_color)

    # 身体变暗
    draw.rectangle([30 + offset_x, 64 + offset_y, 98 + offset_x, 102 + offset_y], fill=(80, 100, 150))


def _draw_celebrating_face(draw, offset_x=0, offset_y=20):
    """狂喜表情：大笑+星星眼+彩带+金色身体"""
    eye_color = (255, 200, 0)
    star_color = (255, 215, 0)
    # 星星眼
    draw.polygon([
        (44 + offset_x, 28 + offset_y), (46 + offset_x, 34 + offset_y),
        (52 + offset_x, 34 + offset_y), (47 + offset_x, 38 + offset_y),
        (49 + offset_x, 44 + offset_y), (44 + offset_x, 40 + offset_y),
        (39 + offset_x, 44 + offset_y), (41 + offset_x, 38 + offset_y),
        (36 + offset_x, 34 + offset_y), (42 + offset_x, 34 + offset_y),
    ], fill=star_color)
    draw.polygon([
        (86 + offset_x, 28 + offset_y), (88 + offset_x, 34 + offset_y),
        (94 + offset_x, 34 + offset_y), (89 + offset_x, 38 + offset_y),
        (91 + offset_x, 44 + offset_y), (86 + offset_x, 40 + offset_y),
        (81 + offset_x, 44 + offset_y), (83 + offset_x, 38 + offset_y),
        (78 + offset_x, 34 + offset_y), (84 + offset_x, 34 + offset_y),
    ], fill=star_color)

    # 大笑嘴巴
    draw.arc([40 + offset_x, 38 + offset_y, 88 + offset_x, 62 + offset_y], 10, 170, fill=eye_color, width=3)

    # 腮红
    blush_color = (255, 150, 150, 120)
    draw.ellipse([28 + offset_x, 40 + offset_y, 40 + offset_x, 50 + offset_y], fill=blush_color)
    draw.ellipse([88 + offset_x, 40 + offset_y, 100 + offset_x, 50 + offset_y], fill=blush_color)

    # 彩带（右上角）
    confetti_colors = [(255, 80, 80), (80, 200, 80), (80, 120, 255), (255, 200, 0)]
    draw.rectangle([96 + offset_x, 2 + offset_y, 100 + offset_x, 10 + offset_y], fill=confetti_colors[0])
    draw.rectangle([106 + offset_x, 6 + offset_y, 110 + offset_x, 14 + offset_y], fill=confetti_colors[1])
    draw.rectangle([112 + offset_x, 0 + offset_y, 116 + offset_x, 8 + offset_y], fill=confetti_colors[2])

    # 金色身体
    draw.rectangle([30 + offset_x, 64 + offset_y, 98 + offset_x, 102 + offset_y], fill=(255, 200, 60))


def _draw_sleeping_face(draw, offset_x=0, offset_y=20):
    """睡觉表情：闭眼+波浪嘴+Zzz+深蓝身体"""
    eye_color = (50, 50, 60)
    # 闭眼（弧线）
    draw.arc([36 + offset_x, 34 + offset_y, 52 + offset_x, 42 + offset_y], 0, 180, fill=eye_color, width=2)
    draw.arc([76 + offset_x, 34 + offset_y, 92 + offset_x, 42 + offset_y], 0, 180, fill=eye_color, width=2)

    # 波浪嘴
    draw.arc([48 + offset_x, 48 + offset_y, 58 + offset_x, 54 + offset_y], 0, 180, fill=eye_color, width=1)
    draw.arc([58 + offset_x, 48 + offset_y, 68 + offset_x, 54 + offset_y], 180, 360, fill=eye_color, width=1)
    draw.arc([68 + offset_x, 48 + offset_y, 78 + offset_x, 54 + offset_y], 0, 180, fill=eye_color, width=1)

    # Zzz（大中小渐变）
    zzz_color = (150, 150, 200)
    draw.text((92 + offset_x, 4 + offset_y), "Z", fill=zzz_color)
    draw.text((104 + offset_x, 0 + offset_y), "z", fill=zzz_color)
    draw.text((112 + offset_x, 4 + offset_y), "z", fill=(200, 200, 230))

    # 深蓝身体
    draw.rectangle([30 + offset_x, 64 + offset_y, 98 + offset_x, 102 + offset_y], fill=(50, 60, 100))


def _draw_thinking_face(draw, offset_x=0, offset_y=20):
    """思考表情：向上看+歪头+问号+深蓝身体"""
    eye_color = (50, 50, 60)
    # 眼睛向上看（瞳孔偏上）
    draw.ellipse([36 + offset_x, 28 + offset_y, 50 + offset_x, 42 + offset_y], fill=(255, 255, 255))
    draw.ellipse([40 + offset_x, 28 + offset_y, 46 + offset_x, 36 + offset_y], fill=eye_color)
    draw.ellipse([78 + offset_x, 28 + offset_y, 92 + offset_x, 42 + offset_y], fill=(255, 255, 255))
    draw.ellipse([82 + offset_x, 28 + offset_y, 88 + offset_x, 36 + offset_y], fill=eye_color)

    # 歪嘴（斜线）
    draw.line([(50 + offset_x, 52 + offset_y), (72 + offset_x, 50 + offset_y), (80 + offset_x, 54 + offset_y)], fill=eye_color, width=2)

    # 问号
    q_color = (255, 200, 60)
    draw.arc([96 + offset_x, 4 + offset_y, 110 + offset_x, 18 + offset_y], 0, 270, fill=q_color, width=2)
    draw.ellipse([102 + offset_x, 20 + offset_y, 106 + offset_x, 24 + offset_y], fill=q_color)

    # 浅蓝身体
    draw.rectangle([30 + offset_x, 64 + offset_y, 98 + offset_x, 102 + offset_y], fill=(80, 120, 180))


def _draw_shocked_face(draw, offset_x=0, offset_y=20):
    """震惊表情：O型眼+O型嘴+闪电+惊色身体"""
    eye_color = (50, 50, 60)
    # O型眼
    draw.ellipse([36 + offset_x, 28 + offset_y, 50 + offset_x, 42 + offset_y], outline=eye_color, width=2)
    draw.ellipse([78 + offset_x, 28 + offset_y, 92 + offset_x, 42 + offset_y], outline=eye_color, width=2)
    # 瞳孔（小点）
    draw.ellipse([41 + offset_x, 33 + offset_y, 45 + offset_x, 37 + offset_y], fill=eye_color)
    draw.ellipse([83 + offset_x, 33 + offset_y, 87 + offset_x, 37 + offset_y], fill=eye_color)

    # O型嘴
    draw.ellipse([54 + offset_x, 46 + offset_y, 74 + offset_x, 62 + offset_y], outline=eye_color, width=2)

    # 闪电符号（右上角）
    lightning_color = (255, 220, 50)
    draw.polygon([
        (100 + offset_x, 0 + offset_y),
        (106 + offset_x, 0 + offset_y),
        (102 + offset_x, 8 + offset_y),
        (110 + offset_x, 8 + offset_y),
        (100 + offset_x, 20 + offset_y),
        (104 + offset_x, 10 + offset_y),
        (96 + offset_x, 10 + offset_y),
    ], fill=lightning_color)

    # 惊色身体（亮黄）
    draw.rectangle([30 + offset_x, 64 + offset_y, 98 + offset_x, 102 + offset_y], fill=(240, 200, 80))


def _draw_peeking_face(draw, offset_x=0, offset_y=20):
    """偷看表情：半闭眼+偏瞳+小嘴+躲在边缘"""
    eye_color = (50, 50, 60)
    # 半闭眼（下弧线 + 小瞳孔从上方露出）
    draw.arc([36 + offset_x, 32 + offset_y, 52 + offset_x, 44 + offset_y], 0, 180, fill=eye_color, width=2)
    draw.arc([76 + offset_x, 32 + offset_y, 92 + offset_x, 44 + offset_y], 0, 180, fill=eye_color, width=2)
    # 瞳孔（从眼线下方偷看，偏右）
    draw.ellipse([42 + offset_x, 34 + offset_y, 48 + offset_x, 40 + offset_y], fill=eye_color)
    draw.ellipse([82 + offset_x, 34 + offset_y, 88 + offset_x, 40 + offset_y], fill=eye_color)

    # 小嘴（小弧线）
    draw.arc([56 + offset_x, 48 + offset_y, 72 + offset_x, 56 + offset_y], 0, 180, fill=eye_color, width=1)

    # 粉色身体
    draw.rectangle([30 + offset_x, 64 + offset_y, 98 + offset_x, 102 + offset_y], fill=(220, 160, 180))


def _draw_bored_face(draw, offset_x=0, offset_y=20):
    """无聊表情：半闭眼+歪嘴+无聊符号+灰色身体"""
    eye_color = (50, 50, 60)
    # 半闭眼（上弧线压下来）
    draw.arc([36 + offset_x, 30 + offset_y, 52 + offset_x, 42 + offset_y], 180, 360, fill=eye_color, width=2)
    draw.arc([76 + offset_x, 30 + offset_y, 92 + offset_x, 42 + offset_y], 180, 360, fill=eye_color, width=2)
    # 小瞳孔
    draw.ellipse([42 + offset_x, 34 + offset_y, 48 + offset_x, 40 + offset_y], fill=eye_color)
    draw.ellipse([82 + offset_x, 34 + offset_y, 88 + offset_x, 40 + offset_y], fill=eye_color)

    # 歪嘴（波浪线）
    draw.line([(48 + offset_x, 52 + offset_y), (58 + offset_x, 54 + offset_y),
               (68 + offset_x, 52 + offset_y), (78 + offset_x, 54 + offset_y)], fill=eye_color, width=2)

    # 无聊符号 ~
    draw.arc([104 + offset_x, 4 + offset_y, 116 + offset_x, 12 + offset_y], 0, 180, fill=(180, 180, 180), width=1)
    draw.arc([104 + offset_x, 8 + offset_y, 116 + offset_x, 16 + offset_y], 180, 360, fill=(180, 180, 180), width=1)

    # 灰色身体
    draw.rectangle([30 + offset_x, 64 + offset_y, 98 + offset_x, 102 + offset_y], fill=(140, 140, 160))


def _draw_wink_face(draw, offset_x=0, offset_y=20):
    """眨眼卖萌：左眼闭+右眼开+吐舌头+粉色身体"""
    eye_color = (50, 50, 60)
    # 左眼闭（弧线）
    draw.arc([36 + offset_x, 34 + offset_y, 52 + offset_x, 42 + offset_y], 0, 180, fill=eye_color, width=2)
    # 右眼睁（圆眼+高光）
    draw.ellipse([78 + offset_x, 30 + offset_y, 90 + offset_x, 42 + offset_y], fill=eye_color)
    draw.ellipse([84 + offset_x, 32 + offset_y, 88 + offset_x, 36 + offset_y], fill=(255, 255, 255))

    # 吐舌头（小半圆从嘴伸出）
    draw.arc([48 + offset_x, 44 + offset_y, 80 + offset_x, 58 + offset_y], 10, 170, fill=eye_color, width=2)
    draw.ellipse([58 + offset_x, 54 + offset_y, 70 + offset_x, 64 + offset_y], fill=(255, 120, 120))

    # 腮红
    blush_color = (255, 150, 150, 120)
    draw.ellipse([28 + offset_x, 42 + offset_y, 40 + offset_x, 52 + offset_y], fill=blush_color)
    draw.ellipse([88 + offset_x, 42 + offset_y, 100 + offset_x, 52 + offset_y], fill=blush_color)

    # 粉色身体
    draw.rectangle([30 + offset_x, 64 + offset_y, 98 + offset_x, 102 + offset_y], fill=(240, 160, 180))


def _draw_love_face(draw, offset_x=0, offset_y=20):
    """爱心表情：爱心眼+微笑+红心飘出+玫红身体"""
    heart_color = (255, 60, 80)
    # 左爱心眼
    draw.polygon([
        (44 + offset_x, 32 + offset_y), (36 + offset_x, 26 + offset_y),
        (36 + offset_x, 22 + offset_y), (40 + offset_x, 20 + offset_y),
        (44 + offset_x, 22 + offset_y), (48 + offset_x, 20 + offset_y),
        (52 + offset_x, 22 + offset_y), (52 + offset_x, 26 + offset_y),
    ], fill=heart_color)
    # 右爱心眼
    draw.polygon([
        (86 + offset_x, 32 + offset_y), (78 + offset_x, 26 + offset_y),
        (78 + offset_x, 22 + offset_y), (82 + offset_x, 20 + offset_y),
        (86 + offset_x, 22 + offset_y), (90 + offset_x, 20 + offset_y),
        (94 + offset_x, 22 + offset_y), (94 + offset_x, 26 + offset_y),
    ], fill=heart_color)

    # 微笑
    eye_color = (50, 50, 60)
    draw.arc([46 + offset_x, 42 + offset_y, 82 + offset_x, 60 + offset_y], 10, 170, fill=eye_color, width=2)

    # 飘出的爱心（右上角）
    draw.polygon([
        (106 + offset_x, 10 + offset_y), (100 + offset_x, 6 + offset_y),
        (100 + offset_x, 2 + offset_y), (103 + offset_x, 0 + offset_y),
        (106 + offset_x, 2 + offset_y), (109 + offset_x, 0 + offset_y),
        (112 + offset_x, 2 + offset_y), (112 + offset_x, 6 + offset_y),
    ], fill=(255, 120, 150))
    draw.polygon([
        (114 + offset_x, 2 + offset_y), (110 + offset_x, 0 + offset_y),
        (110 + offset_x, -2 + offset_y), (112 + offset_x, -4 + offset_y),
        (114 + offset_x, -2 + offset_y), (116 + offset_x, -4 + offset_y),
        (118 + offset_x, -2 + offset_y), (118 + offset_x, 0 + offset_y),
    ], fill=(255, 160, 180))

    # 玫红身体
    draw.rectangle([30 + offset_x, 64 + offset_y, 98 + offset_x, 102 + offset_y], fill=(220, 80, 120))


def _draw_cool_face(draw, offset_x=0, offset_y=20):
    """耍酷表情：墨镜+自信嘴+竖大拇指+深蓝身体"""
    eye_color = (50, 50, 60)
    # 墨镜
    glass_color = (30, 30, 40)
    draw.rounded_rectangle([32 + offset_x, 28 + offset_y, 56 + offset_x, 42 + offset_y], radius=4, fill=glass_color)
    draw.rounded_rectangle([72 + offset_x, 28 + offset_y, 96 + offset_x, 42 + offset_y], radius=4, fill=glass_color)
    draw.line([(56 + offset_x, 34 + offset_y), (72 + offset_x, 34 + offset_y)], fill=glass_color, width=2)
    # 墨镜反光
    shine_color = (80, 80, 100)
    draw.line([(36 + offset_x, 30 + offset_y), (40 + offset_x, 30 + offset_y)], fill=shine_color, width=1)
    draw.line([(76 + offset_x, 30 + offset_y), (80 + offset_x, 30 + offset_y)], fill=shine_color, width=1)

    # 自信嘴（一端上翘）
    draw.line([(48 + offset_x, 52 + offset_y), (68 + offset_x, 52 + offset_y)], fill=eye_color, width=2)
    draw.arc([66 + offset_x, 46 + offset_y, 80 + offset_x, 56 + offset_y], 280, 360, fill=eye_color, width=2)

    # 竖大拇指（右手位置）
    thumb_color = (220, 220, 230)
    draw.rectangle([108 + offset_x, 56 + offset_y, 116 + offset_x, 80 + offset_y], fill=thumb_color)
    draw.rectangle([106 + offset_x, 48 + offset_y, 118 + offset_x, 58 + offset_y], fill=thumb_color)

    # 深蓝身体
    draw.rectangle([30 + offset_x, 64 + offset_y, 98 + offset_x, 102 + offset_y], fill=(40, 60, 120))


def _draw_hungry_face(draw, offset_x=0, offset_y=20):
    """饿了表情：大眼+张嘴+肚子咕咕+橙黄身体"""
    eye_color = (50, 50, 60)
    # 大圆眼（可爱版）
    draw.ellipse([36 + offset_x, 28 + offset_y, 50 + offset_x, 42 + offset_y], fill=(255, 255, 255))
    draw.ellipse([38 + offset_x, 30 + offset_y, 46 + offset_x, 40 + offset_y], fill=eye_color)
    draw.ellipse([40 + offset_x, 30 + offset_y, 43 + offset_x, 34 + offset_y], fill=(255, 255, 255))
    draw.ellipse([78 + offset_x, 28 + offset_y, 92 + offset_x, 42 + offset_y], fill=(255, 255, 255))
    draw.ellipse([80 + offset_x, 30 + offset_y, 88 + offset_x, 40 + offset_y], fill=eye_color)
    draw.ellipse([82 + offset_x, 30 + offset_y, 85 + offset_x, 34 + offset_y], fill=(255, 255, 255))

    # 张嘴（椭圆大口）
    draw.ellipse([50 + offset_x, 44 + offset_y, 78 + offset_x, 60 + offset_y], fill=eye_color)
    draw.ellipse([54 + offset_x, 48 + offset_y, 74 + offset_x, 58 + offset_y], fill=(180, 60, 60))

    # 肚子咕咕符号（右上角）
    draw.arc([100 + offset_x, 2 + offset_y, 112 + offset_x, 10 + offset_y], 0, 180, fill=(200, 150, 50), width=1)
    draw.arc([100 + offset_x, 6 + offset_y, 112 + offset_x, 14 + offset_y], 180, 360, fill=(200, 150, 50), width=1)

    # 饭团图标（左上角）
    rice_color = (255, 255, 255)
    nori_color = (30, 30, 30)
    draw.polygon([
        (10 + offset_x, 14 + offset_y),
        (22 + offset_x, 14 + offset_y),
        (16 + offset_x, 2 + offset_y),
    ], fill=rice_color)
    draw.rectangle([12 + offset_x, 10 + offset_y, 20 + offset_x, 14 + offset_y], fill=nori_color)

    # 橙黄身体
    draw.rectangle([30 + offset_x, 64 + offset_y, 98 + offset_x, 102 + offset_y], fill=(240, 180, 60))


def _draw_dancing_face(draw, offset_x=0, offset_y=20):
    """跳舞表情：弯弯笑眼+张嘴笑+举手+音符+紫色身体"""
    eye_color = (50, 50, 60)
    # 弯弯笑眼
    draw.arc([36 + offset_x, 30 + offset_y, 52 + offset_x, 44 + offset_y], 200, 340, fill=eye_color, width=3)
    draw.arc([76 + offset_x, 30 + offset_y, 92 + offset_x, 44 + offset_y], 200, 340, fill=eye_color, width=3)

    # 张嘴笑
    draw.arc([44 + offset_x, 42 + offset_y, 84 + offset_x, 62 + offset_y], 10, 170, fill=eye_color, width=3)

    # 腮红
    blush_color = (255, 150, 150, 120)
    draw.ellipse([28 + offset_x, 42 + offset_y, 40 + offset_x, 52 + offset_y], fill=blush_color)
    draw.ellipse([88 + offset_x, 42 + offset_y, 100 + offset_x, 52 + offset_y], fill=blush_color)

    # 举手（两只手臂举起）
    arm_up_color = (180, 120, 220)
    draw.rectangle([8 + offset_x, 40 + offset_y, 24 + offset_x, 64 + offset_y], fill=arm_up_color)   # 左手举起
    draw.rectangle([104 + offset_x, 40 + offset_y, 120 + offset_x, 64 + offset_y], fill=arm_up_color)  # 右手举起

    # 音符（右上角）
    note_color = (255, 200, 60)
    draw.ellipse([106 + offset_x, 4 + offset_y, 112 + offset_x, 10 + offset_y], fill=note_color)
    draw.line([(112 + offset_x, 6 + offset_y), (112 + offset_x, 0 + offset_y)], fill=note_color, width=1)
    draw.line([(112 + offset_x, 0 + offset_y), (118 + offset_x, 2 + offset_y)], fill=note_color, width=1)
    # 第二个音符
    draw.ellipse([96 + offset_x, 0 + offset_y, 102 + offset_x, 6 + offset_y], fill=(255, 160, 60))
    draw.line([(102 + offset_x, 2 + offset_y), (102 + offset_x, -4 + offset_y)], fill=(255, 160, 60), width=1)

    # 紫色身体
    draw.rectangle([30 + offset_x, 64 + offset_y, 98 + offset_x, 102 + offset_y], fill=(180, 120, 220))


def _draw_sweat_face(draw, offset_x=0, offset_y=20):
    """紧张流汗：波浪嘴+汗珠+青色身体"""
    eye_color = (50, 50, 60)
    # 紧张眼（略微变形）
    draw.ellipse([36 + offset_x, 30 + offset_y, 50 + offset_x, 42 + offset_y], fill=(255, 255, 255))
    draw.ellipse([40 + offset_x, 32 + offset_y, 46 + offset_x, 40 + offset_y], fill=eye_color)
    draw.ellipse([78 + offset_x, 30 + offset_y, 92 + offset_x, 42 + offset_y], fill=(255, 255, 255))
    draw.ellipse([82 + offset_x, 32 + offset_y, 88 + offset_x, 40 + offset_y], fill=eye_color)

    # 波浪嘴（紧张）
    draw.line([(48 + offset_x, 52 + offset_y), (56 + offset_x, 54 + offset_y),
               (64 + offset_x, 50 + offset_y), (72 + offset_x, 54 + offset_y),
               (80 + offset_x, 52 + offset_y)], fill=eye_color, width=2)

    # 大汗珠（头部右侧）
    sweat_color = (100, 200, 255)
    draw.polygon([
        (96 + offset_x, 20 + offset_y),
        (104 + offset_x, 30 + offset_y),
        (100 + offset_x, 34 + offset_y),
        (92 + offset_x, 30 + offset_y),
    ], fill=sweat_color)

    # 小汗珠（额头）
    draw.polygon([
        (60 + offset_x, 18 + offset_y),
        (64 + offset_x, 24 + offset_y),
        (56 + offset_x, 24 + offset_y),
    ], fill=(150, 220, 255))

    # 压力线（头顶）
    stress_color = (180, 180, 180)
    draw.arc([40 + offset_x, 14 + offset_y, 50 + offset_x, 22 + offset_y], 0, 180, fill=stress_color, width=1)
    draw.arc([54 + offset_x, 12 + offset_y, 64 + offset_x, 20 + offset_y], 0, 180, fill=stress_color, width=1)
    draw.arc([68 + offset_x, 14 + offset_y, 78 + offset_x, 22 + offset_y], 0, 180, fill=stress_color, width=1)

    # 青色身体
    draw.rectangle([30 + offset_x, 64 + offset_y, 98 + offset_x, 102 + offset_y], fill=(80, 180, 180))


def generate_pet_assets():
    """生成全部18种表情的像素桌宠 PNG"""
    if not AUTO_GENERATE_ASSETS:
        return

    os.makedirs(ASSETS_DIR, exist_ok=True)

    face_drawers = {
        "celebrating": _draw_celebrating_face,
        "happy": _draw_happy_face,
        "normal": _draw_normal_face,
        "bored": _draw_bored_face,
        "sad": _draw_sad_face,
        "rest": _draw_rest_face,
        "sleeping": _draw_sleeping_face,
        "angry": _draw_angry_face,
        "shocked": _draw_shocked_face,
        "lonely": _draw_lonely_face,
        "peeking": _draw_peeking_face,
        "thinking": _draw_thinking_face,
        "wink": _draw_wink_face,
        "love": _draw_love_face,
        "cool": _draw_cool_face,
        "hungry": _draw_hungry_face,
        "dancing": _draw_dancing_face,
        "sweat": _draw_sweat_face,
    }

    for state, face_drawer in face_drawers.items():
        img = _create_pixel_grid(128)
        draw = ImageDraw.Draw(img)
        _draw_robot_body(draw)
        face_drawer(draw)

        filename = PET_STATES[state]
        filepath = os.path.join(ASSETS_DIR, filename)
        img.save(filepath, "PNG")
        print(f"[素材生成] {state} -> {filepath}")

    print(f"[素材生成] 全部 {len(face_drawers)} 种表情素材已生成到 {ASSETS_DIR}/")


def check_assets_exist():
    """检查素材是否已存在，不存在则自动生成"""
    for state, filename in PET_STATES.items():
        filepath = os.path.join(ASSETS_DIR, filename)
        if not os.path.exists(filepath):
            print(f"[素材检查] 缺少 {filename}，自动生成中...")
            generate_pet_assets()
            return
    print("[素材检查] 全部素材就绪 ✓")


if __name__ == "__main__":
    generate_pet_assets()
