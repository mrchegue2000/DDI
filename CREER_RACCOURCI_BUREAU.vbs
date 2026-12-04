' ============================================================
'  DDI Prediction - Creation du raccourci bureau
'  Double-cliquer pour recreer le raccourci si besoin
' ============================================================
Option Explicit

Dim WshShell, oLink, sRoot, sTarget, sDesktop, sLnk

Set WshShell = CreateObject("WScript.Shell")

sRoot   = Left(WScript.ScriptFullName, InStrRev(WScript.ScriptFullName, "\"))
sTarget = sRoot & "OUVRIR_PROJET.bat"
sDesktop = WshShell.SpecialFolders("Desktop")
sLnk    = sDesktop & "\DDI Prediction.lnk"

Set oLink = WshShell.CreateShortcut(sLnk)
oLink.TargetPath       = sTarget
oLink.WorkingDirectory = sRoot
oLink.Description      = "Lancer DDI Prediction (backend + frontend)"
oLink.WindowStyle      = 1
oLink.IconLocation     = "%SystemRoot%\system32\cmd.exe, 0"
oLink.Save

MsgBox "Raccourci cree sur le Bureau !" & vbCrLf & vbCrLf & _
       sLnk & vbCrLf & vbCrLf & _
       "Double-cliquez sur DDI Prediction pour lancer.", _
       vbInformation, "DDI Prediction"
