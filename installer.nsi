; 圆明园时光之旅 - 安装脚本
; NSIS Installer Script

!include "MUI2.nsh"

; 定义应用信息
Name "圆明园时光之旅"
OutFile "圆明园时光之旅安装程序.exe"
InstallDir "$PROGRAMFILES\圆明园时光之旅"
InstallDirRegKey HKLM "Software\圆明园时光之旅" "Install_Dir"
RequestExecutionLevel admin

; 界面设置
!define MUI_ICON "图标.ico"
!define MUI_UNICON "图标.ico"
!define MUI_WELCOMEFINISHPAGE_BITMAP "installer-sidebar.bmp"
!define MUI_HEADERIMAGE
!define MUI_HEADERIMAGE_BITMAP "installer-header.bmp"
!define MUI_ABORTWARNING

; 页面
!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_LICENSE "LICENSE.txt"
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH

; 卸载页面
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES

; 语言
!insertmacro MUI_LANGUAGE "SimpChinese"

; 安装部分
Section "主程序" SecMain
  SectionIn RO
  
  ; 设置输出路径
  SetOutPath $INSTDIR
  
  ; 添加文件
  File "dist\圆明园时光之旅.exe"
  File "README.md"
  File "图标.ico"
  
  ; 创建卸载程序
  WriteUninstaller "$INSTDIR\卸载.exe"
  
  ; 写入注册表
  WriteRegStr HKLM "Software\圆明园时光之旅" "Install_Dir" "$INSTDIR"
  WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\圆明园时光之旅" "DisplayName" "圆明园时光之旅"
  WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\圆明园时光之旅" "UninstallString" '"$INSTDIR\卸载.exe"'
  WriteRegDWORD HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\圆明园时光之旅" "NoModify" 1
  WriteRegDWORD HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\圆明园时光之旅" "NoRepair" 1
  
  ; 创建开始菜单快捷方式
  CreateDirectory "$SMPROGRAMS\圆明园时光之旅"
  CreateShortcut "$SMPROGRAMS\圆明园时光之旅\圆明园时光之旅.lnk" "$INSTDIR\圆明园时光之旅.exe"
  CreateShortcut "$SMPROGRAMS\圆明园时光之旅\卸载.lnk" "$INSTDIR\卸载.exe"
  
  ; 创建桌面快捷方式
  CreateShortcut "$DESKTOP\圆明园时光之旅.lnk" "$INSTDIR\圆明园时光之旅.exe"
  
SectionEnd

; 卸载部分
Section "Uninstall"
  ; 删除文件
  Delete "$INSTDIR\圆明园时光之旅.exe"
  Delete "$INSTDIR\README.md"
  Delete "$INSTDIR\图标.ico"
  Delete "$INSTDIR\卸载.exe"
  
  ; 删除目录
  RMDir "$INSTDIR"
  
  ; 删除快捷方式
  Delete "$SMPROGRAMS\圆明园时光之旅\圆明园时光之旅.lnk"
  Delete "$SMPROGRAMS\圆明园时光之旅\卸载.lnk"
  RMDir "$SMPROGRAMS\圆明园时光之旅"
  Delete "$DESKTOP\圆明园时光之旅.lnk"
  
  ; 删除注册表
  DeleteRegKey HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\圆明园时光之旅"
  DeleteRegKey HKLM "Software\圆明园时光之旅"
SectionEnd
