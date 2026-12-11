; 圆明园时光之旅 - Inno Setup 安装脚本
; 版本: 1.0

[Setup]
AppName=圆明园时光之旅
AppVersion=1.0
AppPublisher=圆明园时光之旅开发团队
DefaultDirName={autopf}\圆明园时光之旅
DefaultGroupName=圆明园时光之旅
OutputDir=installer_output
OutputBaseFilename=圆明园时光之旅安装程序
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
SetupIconFile=图标.ico
UninstallDisplayIcon={app}\图标.ico
PrivilegesRequired=admin
PrivilegesRequiredOverridesAllowed=dialog

[Languages]
Name: "chinesesimplified"; MessagesFile: "compiler:Languages\ChineseSimplified.isl"

[Files]
Source: "dist\圆明园时光之旅.exe"; DestDir: "{app}"
Source: "README.md"; DestDir: "{app}"
Source: "图标.ico"; DestDir: "{app}"
Source: "LICENSE.txt"; DestDir: "{app}"

[Icons]
Name: "{group}\圆明园时光之旅"; Filename: "{app}\圆明园时光之旅.exe"
Name: "{group}\卸载"; Filename: "{uninstallexe}"
Name: "{autodesktop}\圆明园时光之旅"; Filename: "{app}\圆明园时光之旅.exe"

[Run]
Filename: "{app}\圆明园时光之旅.exe"; Description: "立即运行游戏"; Flags: nowait postinstall skipifsilent

[UninstallDelete]
Type: filesandordirs; Name: "{app}"
