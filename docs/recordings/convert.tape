# In the guide about importing: turn the export of a browser into YAML.

Output site/assets/recordings/convert.gif

Set Height 440
Source docs/recordings/settings.tape

Sleep 500ms
Type `bmac convert exported.html imported.yaml --strip-dates`
Sleep 300ms
Enter
Wait+Screen /wrote imported\.yaml/
Sleep 1.5s

Sleep 500ms
Type `cat imported.yaml`
Sleep 300ms
Enter
Wait+Screen /www\.python\.org/
Sleep 5s
