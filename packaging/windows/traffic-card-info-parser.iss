#ifndef MyAppVersion
#define MyAppVersion "0.1.0"
#endif
#define RepoRoot AddBackslash(SourcePath) + "..\.."

[Setup]
AppId={{5B08771F-B8ED-43B6-8E52-2C1EF1D99D2D}
AppName=Traffic Card Info Parser
AppVersion={#MyAppVersion}
AppPublisher=guoji1hao
AppPublisherURL=https://github.com/guoji1hao/traffic-card-info-parser
AppSupportURL=https://github.com/guoji1hao/traffic-card-info-parser/issues
AppUpdatesURL=https://github.com/guoji1hao/traffic-card-info-parser/releases
DefaultDirName={localappdata}\Programs\Traffic Card Info Parser
DefaultGroupName=Traffic Card Info Parser
DisableProgramGroupPage=yes
OutputDir={#RepoRoot}\release
OutputBaseFilename=TrafficCardInfoParser-Windows-Setup-{#MyAppVersion}
Compression=lzma
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=lowest
UninstallDisplayIcon={app}\TrafficCardParser.exe

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; GroupDescription: "Additional shortcuts:"; Flags: unchecked

[Files]
Source: "{#RepoRoot}\dist\TrafficCardParser.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "{#RepoRoot}\README.md"; DestDir: "{app}"; Flags: ignoreversion
Source: "{#RepoRoot}\LICENSE"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\Traffic Card Info Parser"; Filename: "{app}\TrafficCardParser.exe"; WorkingDir: "{userdesktop}"
Name: "{autodesktop}\Traffic Card Info Parser"; Filename: "{app}\TrafficCardParser.exe"; WorkingDir: "{userdesktop}"; Tasks: desktopicon

[Run]
Filename: "{app}\TrafficCardParser.exe"; Description: "Launch Traffic Card Info Parser"; WorkingDir: "{userdesktop}"; Flags: nowait postinstall skipifsilent
