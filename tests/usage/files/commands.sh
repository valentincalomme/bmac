# Every line below is run by tests/usage/test_commands.py, in a copy of tests/usage/files
# (with the network off, so the links check visits nothing).

# --8<-- [start:validate]
bmac validate bookmarks.yaml
# --8<-- [end:validate]

# --8<-- [start:build]
bmac build bookmarks.yaml
bmac build bookmarks.yaml -o site/links.html --root "Team"
bmac build --dry-run bookmarks.yaml
bmac build --merge merge/work.yaml merge/home.yaml -o all.html
# --8<-- [end:build]

# --8<-- [start:check]
bmac check bookmarks.yaml
# --8<-- [end:check]

# --8<-- [start:convert]
bmac convert exported.html imported.yaml
bmac convert exported.html imported.json --keep-icons --strip-dates
bmac convert exported.html imported.toml
# --8<-- [end:convert]

# --8<-- [start:chrome]
bmac convert --from chrome-json Bookmarks from-chrome.yaml
# --8<-- [end:chrome]

# --8<-- [start:fmt]
bmac fmt bookmarks.yaml
bmac fmt --check bookmarks.yaml
bmac fmt --urls bookmarks.yaml
# --8<-- [end:fmt]

# --8<-- [start:links]
bmac links bookmarks.yaml
# --8<-- [end:links]
