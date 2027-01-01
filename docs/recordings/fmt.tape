# In the guide about writing: give a file one layout.

Output site/assets/recordings/fmt.gif

Set Height 710
Source docs/recordings/settings.tape

Sleep 500ms
Type `cat untidy.yaml`
Sleep 300ms
Enter
Wait+Screen /ruff/
Sleep 3s

Sleep 500ms
Type `bmac fmt untidy.yaml`
Sleep 300ms
Enter
Wait+Screen /formatted untidy/
Sleep 1.5s

Sleep 500ms
Type `cat untidy.yaml`
Sleep 300ms
Enter
Wait+Screen /  - Handbook: https/
Sleep 5s
