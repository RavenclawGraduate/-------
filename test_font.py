# -*- coding: utf-8 -*-
"""测试字体加载"""
import pygame
import sys

pygame.init()

# 测试字体加载
FONT_NAMES = [
    "microsoftyahei", "msyh", "dengxian", "simhei", "simsun",
    "microsoftyaheiui", "fangsong", "kaiti", "youyuan",
    "pingfangsc", "notosanscjksc", "wenquanyimicrohei",
    "arial", "tahoma"
]

print("正在测试字体加载...")
for name in FONT_NAMES:
    try:
        font = pygame.font.SysFont(name, 24)
        test_surface = font.render("测试中文 Test", True, (255, 255, 255))
        width = test_surface.get_width()
        print(f"✓ {name}: 宽度={width}")
        if width > 100:  # 能够正常渲染中文
            print(f"  ✓✓ 找到可用字体: {name}")
            break
    except Exception as e:
        print(f"✗ {name}: {e}")

print("\n字体测试完成！")
pygame.quit()
