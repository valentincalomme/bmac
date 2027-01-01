# In the guide about dead links. It visits two pages of this site, of which one never existed.

Output site/assets/recordings/links.gif

Set Height 600
Source docs/recordings/settings.tape

Sleep 500ms
Type `cat old-links.yaml`
Sleep 300ms
Enter
Wait+Screen /bmac/
Sleep 2s

Sleep 500ms
Type `bmac links old-links.yaml`
Sleep 300ms
Enter
Wait+Screen /Total/
Sleep 6s
