Unicode true
RequestExecutionLevel user
!include "MUI2.nsh"
!include "x64.nsh"
Name "SciTaste 工作台"
OutFile "${BUILD}/SciTaste-Setup-0.5.1-x64.exe"
InstallDir "$LOCALAPPDATA\Programs\SciTaste"
SetCompressor /SOLID lzma
VIProductVersion "0.5.1.0"
VIAddVersionKey "ProductName" "SciTaste Desktop"
VIAddVersionKey "ProductVersion" "0.5.1"
VIAddVersionKey "FileDescription" "SciTaste 工作台安装程序"
VIAddVersionKey "FileVersion" "0.5.1"
VIAddVersionKey "LegalCopyright" "SciTaste"
!define MUI_ICON "${BUILD}/icon.png.ico"
!define MUI_UNICON "${BUILD}/icon.png.ico"
!define MUI_ABORTWARNING
!define MUI_FINISHPAGE_RUN "$INSTDIR\SciTaste.exe"
!define MUI_FINISHPAGE_RUN_TEXT "启动 SciTaste 工作台"
!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "SimpChinese"
!define KEY "Software\Microsoft\Windows\CurrentVersion\Uninstall\SciTasteDesktop"
Function .onInit
  ${IfNot} ${RunningX64}
    MessageBox MB_OK "此版本需要 64 位 Windows。" /SD IDOK
    Abort
  ${EndIf}
FunctionEnd
Section
  SetShellVarContext current
  SetOutPath "$INSTDIR"
  SetOverwrite on
  File "${BUILD}/SciTaste.exe"
  File "${BUILD}/NOTICE.txt"
  File "${BUILD}/SciTaste-Station.pyz"
  File "${BUILD}/ResearchDesk.cmd"
  CreateShortcut "$SMPROGRAMS\SciTaste 科研台.lnk" "$INSTDIR\ResearchDesk.cmd" "" "$INSTDIR\SciTaste.exe"
  WriteUninstaller "$INSTDIR\Uninstall.exe"
  CreateShortcut "$SMPROGRAMS\SciTaste 工作台.lnk" "$INSTDIR\SciTaste.exe"
  CreateShortcut "$DESKTOP\SciTaste 工作台.lnk" "$INSTDIR\SciTaste.exe"
  WriteRegStr HKCU "${KEY}" "DisplayName" "SciTaste 工作台"
  WriteRegStr HKCU "${KEY}" "DisplayVersion" "0.5.1"
  WriteRegStr HKCU "${KEY}" "DisplayIcon" "$INSTDIR\SciTaste.exe"
  WriteRegStr HKCU "${KEY}" "InstallLocation" "$INSTDIR"
  WriteRegStr HKCU "${KEY}" "UninstallString" '"$INSTDIR\Uninstall.exe"'
  WriteRegStr HKCU "${KEY}" "QuietUninstallString" '"$INSTDIR\Uninstall.exe" /S'
  WriteRegDWORD HKCU "${KEY}" "NoRepair" 1
  WriteRegDWORD HKCU "${KEY}" "NoModify" 1
SectionEnd
Section "Uninstall"
  SetShellVarContext current
  Delete "$SMPROGRAMS\SciTaste 工作台.lnk"
  Delete "$DESKTOP\SciTaste 工作台.lnk"
  Delete "$SMPROGRAMS\SciTaste 科研台.lnk"
  Delete "$INSTDIR\ResearchDesk.cmd"
  Delete "$INSTDIR\SciTaste-Station.pyz"
  Delete "$INSTDIR\SciTaste.exe"
  Delete "$INSTDIR\NOTICE.txt"
  Delete "$INSTDIR\Uninstall.exe"
  RMDir "$INSTDIR"
  DeleteRegKey HKCU "${KEY}"
SectionEnd
