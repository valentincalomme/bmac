# In the guide about hooks and CI: forget to build, and let bmac notice.

Output site/assets/recordings/check.gif

Set Height 400
Source docs/recordings/settings.tape

Sleep 500ms
Type `bmac build bookmarks.yaml`
Sleep 300ms
Enter
Wait+Screen /wrote bookmarks\.html/
Sleep 1.5s

Sleep 500ms
Type `echo '  - Rust: https://www.rust-lang.org' >> bookmarks.yaml`
Sleep 300ms
Enter
Wait+Screen /rust-lang/
Sleep 1s

Sleep 500ms
Type `bmac check bookmarks.yaml`
Sleep 300ms
Enter
Wait+Screen /run: bmac build/
Sleep 3s

Sleep 500ms
Type `bmac build bookmarks.yaml`
Sleep 300ms
Enter
Wait+Screen /wrote bookmarks/
Sleep 1s

Sleep 500ms
Type `bmac check bookmarks.yaml`
Sleep 300ms
Enter
Wait+Screen /is up to date/
Sleep 5s
