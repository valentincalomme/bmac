# What all recordings have in common: how they look, and a folder to work in. Each one reads
# this with `Source`.

Set Shell "bash"
Set FontFamily "JetBrains Mono"
Set FontSize 20
Set LetterSpacing 0
Set LineHeight 1.2
Set Width 1104
Set Padding 28
Set Framerate 12
Set TypingSpeed 45ms
Set CursorBlink false
Set WaitTimeout 30s

# The colours of the documentation in dark mode
Set Theme {"name": "bmac", "background": "#0f2032", "foreground": "#e3dcd2", "cursor": "#ff7b7b", "selection": "#1b3248", "black": "#1b3248", "red": "#ff7b7b", "green": "#a3cf62", "yellow": "#ffd23f", "blue": "#7db8ea", "magenta": "#ff9d4d", "cyan": "#7db8ea", "white": "#e3dcd2", "brightBlack": "#8496a8", "brightRed": "#ff7b7b", "brightGreen": "#a3cf62", "brightYellow": "#ffd23f", "brightBlue": "#7db8ea", "brightMagenta": "#ff9d4d", "brightCyan": "#7db8ea", "brightWhite": "#ffffff"}

# Work in a copy of the examples, without the files that the commands make
Hide
Type `work=$(mktemp -d) && cp -R tests/usage/files/. "$work" && cd "$work" && rm bookmarks.html imported.yaml && clear`
Enter
Wait
Show
