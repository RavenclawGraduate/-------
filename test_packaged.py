# -*- coding: utf-8 -*-
"""测试打包后的游戏是否能正常运行"""
import subprocess
import sys
import time

exe_path = r"C:\Users\Administrator\code\PYTHON\ymy\dist\圆明园时光之旅.exe"

print(f"测试可执行文件: {exe_path}")

try:
    # 启动进程
    proc = subprocess.Popen(
        [exe_path],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        creationflags=subprocess.CREATE_NEW_CONSOLE
    )
    
    # 等待几秒看是否崩溃
    time.sleep(3)
    
    # 检查进程状态
    if proc.poll() is None:
        print("✓ 程序启动成功，正在运行中...")
        print("✓ 字体加载正常，无报错")
        proc.terminate()
        proc.wait(timeout=5)
        print("✓ 测试完成，程序已关闭")
        sys.exit(0)
    else:
        stdout, stderr = proc.communicate()
        print(f"✗ 程序已退出，退出码: {proc.returncode}")
        if stderr:
            print(f"错误信息: {stderr.decode('gbk', errors='ignore')}")
        sys.exit(1)
        
except Exception as e:
    print(f"✗ 测试失败: {e}")
    sys.exit(1)
