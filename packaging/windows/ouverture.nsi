; Installer for Windows 10 and 11, 64 bit. Goes into the user's own folder, so no administrator is needed.
Unicode true
SetCompressor /SOLID lzma
!include MUI2.nsh
!include x64.nsh
!define KEY "Software\Microsoft\Windows\CurrentVersion\Uninstall\Ouverture"
!define HOME "$LOCALAPPDATA\Programs\Ouverture"
; key and folder before the new name
!define OLDKEY "Software\Microsoft\Windows\CurrentVersion\Uninstall\Tabiya"
!define OLDHOME "$LOCALAPPDATA\Programs\Tabiya"
Name "Ouverture"
OutFile "${OUT}"
InstallDir "${HOME}"
RequestExecutionLevel user
VIProductVersion "${VERSION}.0.0"
VIAddVersionKey ProductName "Ouverture"
VIAddVersionKey FileDescription "Ouverture, chess trainer"
VIAddVersionKey FileVersion "${VERSION}"
VIAddVersionKey LegalCopyright "GPL-3.0-or-later"
!define MUI_ICON "Ouverture\ouverture.ico"
!define MUI_UNICON "Ouverture\ouverture.ico"
!define MUI_FINISHPAGE_RUN "$INSTDIR\python\pythonw.exe"
!define MUI_FINISHPAGE_RUN_PARAMETERS "-P -m ouverture"
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "English"

Function .onInit
  ${IfNot} ${RunningX64}
    MessageBox MB_OK|MB_ICONSTOP "Ouverture needs a 64 bit Windows." /SD IDOK
    Abort
  ${EndIf}
FunctionEnd

Section
  ClearErrors
  Delete "${OLDHOME}\python\pythonw.exe"
  Delete "${OLDHOME}\python\python.exe"
  IfErrors running
  SetOutPath "$INSTDIR"
  SetOverwrite try
  File /r "Ouverture\*"
  IfErrors 0 copied
  running:
    MessageBox MB_OK|MB_ICONSTOP "Ouverture is still running. Please close it and start the installer again." /SD IDOK
    Abort
  copied:
  IfFileExists "${OLDHOME}\python\Lib\*.*" 0 +5
    RMDir /r "${OLDHOME}\python"
    RMDir /r "${OLDHOME}\tabiya"
    Delete "${OLDHOME}\*.*"
    RMDir "${OLDHOME}"
  DeleteRegKey HKCU "${OLDKEY}"
  CreateShortCut "$SMPROGRAMS\Ouverture.lnk" "$INSTDIR\python\pythonw.exe" "-P -m ouverture" "$INSTDIR\ouverture.ico"
  CreateShortCut "$DESKTOP\Ouverture.lnk" "$INSTDIR\python\pythonw.exe" "-P -m ouverture" "$INSTDIR\ouverture.ico"
  Delete "$SMPROGRAMS\Tabiya.lnk"
  Delete "$DESKTOP\Tabiya.lnk"
  WriteUninstaller "$INSTDIR\uninstall.exe"
  WriteRegStr HKCU "${KEY}" DisplayName "Ouverture"
  WriteRegStr HKCU "${KEY}" DisplayVersion "${VERSION}"
  WriteRegStr HKCU "${KEY}" DisplayIcon "$INSTDIR\ouverture.ico"
  WriteRegStr HKCU "${KEY}" Publisher "Ouverture"
  WriteRegStr HKCU "${KEY}" UninstallString '"$INSTDIR\uninstall.exe"'
  WriteRegDWORD HKCU "${KEY}" NoModify 1
  WriteRegDWORD HKCU "${KEY}" NoRepair 1
SectionEnd

; Only the folder this installer made; the progress in %LOCALAPPDATA%\ouverture stays.
Section Uninstall
  IfFileExists "${HOME}\python\pythonw.exe" 0 +5
    RMDir /r "${HOME}\python"
    RMDir /r "${HOME}\ouverture"
    Delete "${HOME}\*.*"
    RMDir "${HOME}"
  Delete "$SMPROGRAMS\Ouverture.lnk"
  Delete "$DESKTOP\Ouverture.lnk"
  DeleteRegKey HKCU "${KEY}"
SectionEnd
