' PRISM card pack site - start local server with a hidden window.
' Double-click to run, or put a shortcut in shell:startup to auto-start at logon.
Set fso = CreateObject("Scripting.FileSystemObject")
Set sh = CreateObject("WScript.Shell")

proj = fso.GetParentFolderName(WScript.ScriptFullName)
sh.CurrentDirectory = proj

nodePath = "C:\Users\TDWHZ\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\node\bin\node.exe"
If Not fso.FileExists(nodePath) Then nodePath = "node"

sh.Run """" & nodePath & """ server.mjs", 0, False
