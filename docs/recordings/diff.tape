# In the guide about updating: see what an import will change, and that nothing is left after it.

Output site/assets/recordings/diff.gif

Set Height 400
Source docs/recordings/settings.tape

Sleep 500ms
Type `bmac diff last-import.html bookmarks.yaml`
Sleep 300ms
Enter
Wait+Screen /moved uv/
Sleep 3s

Sleep 500ms
Type `bmac build bookmarks.yaml`
Sleep 300ms
Enter
Wait+Screen /wrote bookmarks\.html/
Sleep 1.5s

Sleep 500ms
Type `bmac diff bookmarks.html bookmarks.yaml`
Sleep 300ms
Enter
Wait+Screen /no changes/
Sleep 5s
