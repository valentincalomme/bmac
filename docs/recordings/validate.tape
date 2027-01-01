# In the guide about rules: see which bookmarks a team refuses.

Output site/assets/recordings/validate.gif

Set Height 560
Source docs/recordings/settings.tape

Sleep 500ms
Type `cat team-rules.yaml`
Sleep 300ms
Enter
Wait+Screen /token/
Sleep 3s

Sleep 500ms
Type `bmac validate team-rules.yaml`
Sleep 300ms
Enter
Wait+Screen /matches no pattern/
Sleep 6s
