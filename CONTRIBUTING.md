# Contributing

Thank you for helping! [How to help](https://valentincalomme.github.io/bmac/dev/contributing/) explains how to report a problem, set up the project and open a pull request. To read it here instead, open [docs/contributing/index.md](docs/contributing/index.md).

The easiest way to start is with [mise](https://mise.jdx.dev/getting-started.html):

```sh
mise trust && mise install   # installs uv and just
mise exec -- just install    # sets up .venv and the git hooks
mise exec -- just check      # runs the linters, type checker and tests
```
