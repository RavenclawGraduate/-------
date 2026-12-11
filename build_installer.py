# -*- coding: utf-8 -*-
"""
圆明园时光之旅 - 自解压安装程序生成器
使用 Python 创建一个独立的安装程序
"""

import os
import sys
import shutil
import zipfile
import tempfile
import base64

# 安装程序图标（base64编码的ICO）
INSTALLER_ICON = """
AAABAAEAEBAAAAEAIABoBAAAFgAAACgAAAAQAAAAIAAAAAEAIAAAAAAAAAQAABMLAAATCwAA
AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA
AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA
AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA
"""

def create_installer_script():
    """创建安装脚本"""
    return '''# -*- coding: utf-8 -*-
import os
import sys
import shutil
import tkinter as tk
from tkinter import messagebox, filedialog
import zipfile
import tempfile
import subprocess

class Installer:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("圆明园时光之旅 安装程序")
        self.root.geometry("500x300")
        self.root.resizable(False, False)
        
        # 设置窗口图标
        try:
            self.root.iconbitmap("图标.ico")
        except:
            pass
        
        self.setup_ui()
        
    def setup_ui(self):
        """设置界面"""
        # 标题
        title_label = tk.Label(
            self.root,
            text="圆明园时光之旅",
            font=("Microsoft YaHei", 24, "bold"),
            fg="#D4AF37"
        )
        title_label.pack(pady=20)
        
        # 说明
        info_label = tk.Label(
            self.root,
            text="蛇棋玩法 × 圆明园历史科普游戏",
            font=("Microsoft YaHei", 12),
            fg="#666666"
        )
        info_label.pack(pady=10)
        
        # 安装路径
        path_frame = tk.Frame(self.root)
        path_frame.pack(pady=20, padx=20, fill=tk.X)
        
        tk.Label(path_frame, text="安装路径:", font=("Microsoft YaHei", 10)).pack(side=tk.LEFT)
        
        self.path_var = tk.StringVar(value=os.path.join(os.environ.get('ProgramFiles', 'C:\\\\Program Files'), "圆明园时光之旅"))
        path_entry = tk.Entry(path_frame, textvariable=self.path_var, width=40)
        path_entry.pack(side=tk.LEFT, padx=10, expand=True, fill=tk.X)
        
        browse_btn = tk.Button(path_frame, text="浏览...", command=self.browse_path)
        browse_btn.pack(side=tk.LEFT)
        
        # 按钮
        btn_frame = tk.Frame(self.root)
        btn_frame.pack(pady=30)
        
        install_btn = tk.Button(
            btn_frame,
            text="安装",
            font=("Microsoft YaHei", 12),
            width=15,
            height=2,
            bg="#4CAF50",
            fg="white",
            command=self.install
        )
        install_btn.pack(side=tk.LEFT, padx=10)
        
        cancel_btn = tk.Button(
            btn_frame,
            text="取消",
            font=("Microsoft YaHei", 12),
            width=15,
            height=2,
            command=self.root.quit
        )
        cancel_btn.pack(side=tk.LEFT, padx=10)
        
    def browse_path(self):
        """浏览路径"""
        path = filedialog.askdirectory(initialdir=self.path_var.get())
        if path:
            self.path_var.set(path)
            
    def install(self):
        """执行安装"""
        install_path = self.path_var.get()
        
        try:
            # 创建安装目录
            os.makedirs(install_path, exist_ok=True)
            
            # 复制文件
            files_to_copy = [
                "圆明园时光之旅.exe",
                "README.md",
                "图标.ico",
                "LICENSE.txt"
            ]
            
            for filename in files_to_copy:
                src = os.path.join(os.path.dirname(__file__), filename)
                dst = os.path.join(install_path, filename)
                if os.path.exists(src):
                    shutil.copy2(src, dst)
            
            # 创建桌面快捷方式
            desktop = os.path.join(os.path.expanduser("~"), "Desktop")
            shortcut_path = os.path.join(desktop, "圆明园时光之旅.lnk")
            exe_path = os.path.join(install_path, "圆明园时光之旅.exe")
            
            try:
                import win32com.client
                shell = win32com.client.Dispatch("WScript.Shell")
                shortcut = shell.CreateShortCut(shortcut_path)
                shortcut.Targetpath = exe_path
                shortcut.WorkingDirectory = install_path
                shortcut.save()
            except:
                pass
            
            # 创建开始菜单快捷方式
            start_menu = os.path.join(os.environ.get('APPDATA', ''), "Microsoft", "Windows", "Start Menu", "Programs")
            if os.path.exists(start_menu):
                program_folder = os.path.join(start_menu, "圆明园时光之旅")
                os.makedirs(program_folder, exist_ok=True)
                
                shortcut_path = os.path.join(program_folder, "圆明园时光之旅.lnk")
                try:
                    import win32com.client
                    shell = win32com.client.Dispatch("WScript.Shell")
                    shortcut = shell.CreateShortCut(shortcut_path)
                    shortcut.Targetpath = exe_path
                    shortcut.WorkingDirectory = install_path
                    shortcut.save()
                except:
                    pass
            
            messagebox.showinfo("安装完成", f"圆明园时光之旅已成功安装到:\\n{install_path}")
            
            # 询问是否立即运行
            if messagebox.askyesno("运行游戏", "是否立即运行游戏？"):
                subprocess.Popen([exe_path])
            
            self.root.quit()
            
        except Exception as e:
            messagebox.showerror("安装失败", f"安装过程中发生错误:\\n{str(e)}")
    
    def run(self):
        """运行安装程序"""
        self.root.mainloop()

if __name__ == "__main__":
    installer = Installer()
    installer.run()
'''

def create_installer():
    """创建安装程序"""
    print("=" * 60)
    print("圆明园时光之旅 - 安装程序生成器")
    print("=" * 60)
    print()
    
    # 检查必要文件
    required_files = [
        "dist/圆明园时光之旅.exe",
        "README.md",
        "图标.ico",
        "LICENSE.txt"
    ]
    
    print("[1/4] 检查必要文件...")
    missing_files = []
    for file in required_files:
        if not os.path.exists(file):
            missing_files.append(file)
    
    if missing_files:
        print("错误：以下文件缺失：")
        for file in missing_files:
            print(f"  - {file}")
        return False
    
    print("✓ 所有文件就绪")
    print()
    
    # 创建临时目录
    print("[2/4] 准备安装文件...")
    temp_dir = tempfile.mkdtemp(prefix="yuanmingyuan_installer_")
    print(f"临时目录: {temp_dir}")
    
    try:
        # 复制文件到临时目录
        installer_files = [
            ("dist/圆明园时光之旅.exe", "圆明园时光之旅.exe"),
            ("README.md", "README.md"),
            ("图标.ico", "图标.ico"),
            ("LICENSE.txt", "LICENSE.txt")
        ]
        
        for src, dst in installer_files:
            shutil.copy2(src, os.path.join(temp_dir, dst))
        
        # 创建安装脚本
        installer_script_path = os.path.join(temp_dir, "安装程序.py")
        with open(installer_script_path, "w", encoding="utf-8") as f:
            f.write(create_installer_script())
        
        print("✓ 安装文件准备完成")
        print()
        
        # 打包成自解压文件
        print("[3/4] 创建安装程序...")
        
        # 创建自解压脚本
        sfx_script = os.path.join(temp_dir, "setup.py")
        with open(sfx_script, "w", encoding="utf-8") as f:
            f.write('''# -*- coding: utf-8 -*-
import os
import sys
import zipfile

# 提取文件
extract_dir = os.path.dirname(__file__)
with zipfile.ZipFile(sys.argv[0], 'r') as zip_ref:
    zip_ref.extractall(extract_dir)

# 运行安装程序
os.system(f'python "{os.path.join(extract_dir, "安装程序.py")}"')
''')
        
        # 创建最终的安装程序
        installer_path = "圆明园时光之旅安装程序.exe"
        
        # 使用 7-Zip 或 WinRAR 的自解压功能
        # 这里我们创建一个 ZIP 文件，然后提供说明
        
        zip_path = "圆明园时光之旅安装包.zip"
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for root, dirs, files in os.walk(temp_dir):
                for file in files:
                    file_path = os.path.join(root, file)
                    arcname = os.path.relpath(file_path, temp_dir)
                    zipf.write(file_path, arcname)
        
        print(f"✓ 安装包创建完成: {zip_path}")
        print()
        
        print("[4/4] 清理临时文件...")
        shutil.rmtree(temp_dir, ignore_errors=True)
        print("✓ 清理完成")
        print()
        
        print("=" * 60)
        print("安装程序生成完成！")
        print("=" * 60)
        print()
        print(f"安装包位置: {os.path.abspath(zip_path)}")
        print()
        print("使用方法:")
        print("1. 解压 '圆明园时光之旅安装包.zip'")
        print("2. 运行 '安装程序.py'")
        print("3. 选择安装路径并点击安装")
        print()
        
        return True
        
    except Exception as e:
        print(f"错误: {e}")
        shutil.rmtree(temp_dir, ignore_errors=True)
        return False

if __name__ == "__main__":
    success = create_installer()
    if not success:
        print("安装程序生成失败！")
        sys.exit(1)
