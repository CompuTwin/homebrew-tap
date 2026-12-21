# CompuTwin for Homebrew

Install the prebuilt CLI preview on Apple Silicon with macOS 14 or later.

```sh
brew install computwin/tap/computwin
"$(brew --prefix computwin)/bin/computwin" --version
brew test computwin/tap/computwin
```

[Trace a signal through the included board](https://computwin.org/#get-started).
The examples, device libraries and specifications are in
`$(brew --prefix computwin)/share/computwin`. Use
`"$(brew --prefix computwin)/bin/computwin" --version` if another copy comes first on your PATH.

To upgrade the preview, run `brew update` followed by `brew upgrade computwin/tap/computwin`.

Try the [nine examples and agent prompts](https://computwin.org/computwin/learning/runnable-examples/) with Python 3.9 or later.

```sh
ct="$(brew --prefix computwin)"
python3 "$ct/share/computwin/examples/quickstart/run.py" outage --json
```

For Linux, follow the [source setup](https://computwin.org/computwin/learning/setup/).
[Source](https://github.com/CompuTwin/computwin) · [Releases](https://github.com/CompuTwin/computwin/releases)
