# -*- coding: utf-8 -*-
"""
圆明园时光之旅 - 单文件安装程序
"""

import os
import sys
import shutil
import tkinter as tk
from tkinter import messagebox, filedialog
import tempfile
import subprocess

class Installer:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("圆明园时光之旅 - 安装程序")
        self.root.geometry("600x450")
        self.root.resizable(False, False)
        
        # 获取资源路径
        if getattr(sys, 'frozen', False):
            self.resource_path = sys._MEIPASS
        else:
            self.resource_path = os.path.dirname(__file__)
        
        self.setup_ui()
        
    def setup_ui(self):
        """设置界面"""
        # 标题框架
        title_frame = tk.Frame(self.root, pady=20)
        title_frame.pack(fill=tk.X)
        
        tk.Label(
            title_frame,
            text="圆明园时光之旅",
            font=("Arial", 32, "bold"),
            fg="#D4AF37"
        ).pack()
        
        tk.Label(
            title_frame,
            text="蛇棋玩法 × 圆明园历史科普游戏",
            font=("Arial", 12),
            fg="#666666"
        ).pack(pady=5)
        
        # 安装路径框架
        path_frame = tk.Frame(self.root, padx=40, pady=20)
        path_frame.pack(fill=tk.X)
        
        tk.Label(
            path_frame,
            text="请选择安装路径：",
            font=("Arial", 11, "bold")
        ).pack(anchor=tk.W)
        
        # 路径输入和浏览按钮
        path_input_frame = tk.Frame(path_frame)
        path_input_frame.pack(fill=tk.X, pady=10)
        
        self.path_var = tk.StringVar(value=self.get_default_install_path())
        path_entry = tk.Entry(
            path_input_frame,
            textvariable=self.path_var,
            font=("Arial", 10),
            width=50
        )
        path_entry.pack(side=tk.LEFT, padx=(0, 10), fill=tk.X, expand=True)
        
        browse_btn = tk.Button(
            path_input_frame,
            text="浏览...",
            font=("Arial", 10),
            width=10,
            command=self.browse_path
        )
        browse_btn.pack(side=tk.RIGHT)
        
        # 按钮框架
        btn_frame = tk.Frame(self.root, pady=40)
        btn_frame.pack()
        
        install_btn = tk.Button(
            btn_frame,
            text="开始安装",
            font=("Arial", 16, "bold"),
            width=20,
            height=3,
            bg="#27AE60",
            fg="white",
            activebackground="#229954",
            activeforeground="white",
            cursor="hand2",
            command=self.install
        )
        install_btn.pack(pady=10)
        
        cancel_btn = tk.Button(
            btn_frame,
            text="取消",
            font=("Arial", 14),
            width=20,
            height=2,
            command=self.root.quit
        )
        cancel_btn.pack(pady=5)
        
        # 底部信息
        tk.Label(
            self.root,
            text="版本 1.0 | 仅供学习和教育目的使用",
            font=("Arial", 9),
            fg="#999999"
        ).pack(side=tk.BOTTOM, pady=10)
        
    def get_default_install_path(self):
        """获取默认安装路径"""
        program_files = os.environ.get('ProgramFiles', 'C:\\Program Files')
        return os.path.join(program_files, "圆明园时光之旅")
        
    def browse_path(self):
        """浏览路径"""
        path = filedialog.askdirectory(initialdir=self.path_var.get())
        if path:
            self.path_var.set(path)
            
    def install(self):
        """执行安装"""
        install_path = self.path_var.get()
        
        # 创建进度窗口
        progress_window = tk.Toplevel(self.root)
        progress_window.title("安装中...")
        progress_window.geometry("400x200")
        progress_window.resizable(False, False)
        progress_window.transient(self.root)
        progress_window.grab_set()
        
        tk.Label(
            progress_window,
            text="正在安装，请稍候...",
            font=("Arial", 14)
        ).pack(pady=40)
        
        progress_bar = tk.Label(
            progress_window,
            text="准备中...",
            font=("Arial", 10)
        )
        progress_bar.pack(pady=10)
        
        progress_window.update()
        
        try:
            # 创建安装目录
            progress_bar.config(text="创建安装目录...")
            progress_window.update()
            os.makedirs(install_path, exist_ok=True)
            
            # 复制文件
            files_to_copy = [
                ("圆明园时光之旅.exe", "圆明园时光之旅.exe"),
                ("README.md", "README.md"),
                ("图标.ico", "图标.ico"),
                ("LICENSE.txt", "LICENSE.txt")
            ]
            
            for i, (src_name, dst_name) in enumerate(files_to_copy, 1):
                progress_bar.config(text=f"复制文件 {i}/{len(files_to_copy)}...")
                progress_window.update()
                
                src = os.path.join(self.resource_path, src_name)
                dst = os.path.join(install_path, dst_name)
                if os.path.exists(src):
                    shutil.copy2(src, dst)
            
            # 创建快捷方式
            progress_bar.config(text="创建快捷方式...")
            progress_window.update()
            
            exe_path = os.path.join(install_path, "圆明园时光之旅.exe")
            
            try:
                # 创建桌面快捷方式
                desktop = os.path.join(os.path.expanduser("~"), "Desktop")
                shortcut_path = os.path.join(desktop, "圆明园时光之旅.lnk")
                
                ps_script = f'''
$WshShell = New-Object -comObject WScript.Shell
$Shortcut = $WshShell.CreateShortcut("{shortcut_path}")
$Shortcut.TargetPath = "{exe_path}"
$Shortcut.WorkingDirectory = "{install_path}"
$Shortcut.IconLocation = "{os.path.join(install_path, '图标.ico')}"
$Shortcut.Save()
'''
                subprocess.run(["powershell", "-Command", ps_script], shell=True, capture_output=True)
                
                # 创建开始菜单快捷方式
                start_menu = os.path.join(
                    os.environ.get('APPDATA', ''),
                    "Microsoft",
                    "Windows",
                    "Start Menu",
                    "Programs"
                )
                if os.path.exists(start_menu):
                    program_folder = os.path.join(start_menu, "圆明园时光之旅")
                    os.makedirs(program_folder, exist_ok=True)
                    
                    shortcut_path = os.path.join(program_folder, "圆明园时光之旅.lnk")
                    ps_script = f'''
$WshShell = New-Object -comObject WScript.Shell
$Shortcut = $WshShell.CreateShortcut("{shortcut_path}")
$Shortcut.TargetPath = "{exe_path}"
$Shortcut.WorkingDirectory = "{install_path}"
$Shortcut.IconLocation = "{os.path.join(install_path, '图标.ico')}"
$Shortcut.Save()
'''
                    subprocess.run(["powershell", "-Command", ps_script], shell=True, capture_output=True)
            except Exception as e:
                print(f"创建快捷方式时出错: {e}")
            
            progress_window.destroy()
            
            messagebox.showinfo(
                "安装完成",
                f"圆明园时光之旅已成功安装到:\n{install_path}\n\n"
                f"您可以从桌面或开始菜单启动游戏。"
            )
            
            # 询问是否立即运行
            if messagebox.askyesno("运行游戏", "是否立即运行游戏？"):
                subprocess.Popen([exe_path])
            
            self.root.quit()
            
        except Exception as e:
            progress_window.destroy()
            messagebox.showerror("安装失败", f"安装过程中发生错误:\n{str(e)}")
    
    def run(self):
        """运行安装程序"""
        self.root.mainloop()

def main():
    """主函数"""
    installer = Installer()
    installer.run()

if __name__ == "__main__":
    main()
