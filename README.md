# CompuTwin for Homebrew

Install the prebuilt CLI preview on Apple Silicon with macOS 14 or later.

```sh
brew install computwin/tap/computwin
computwin import local
```

[Import your computer, a Kubernetes node pool or a cable sheet](https://computwin.org/computwin/learning/hardware/).
The imports are built into the CLI as of 0.2.0-preview.3. Kubernetes uses your configured kubectl context.
You can [supply your own provider](https://github.com/CompuTwin/computwin/tree/main/examples/import-kit) with `--plugin`.

Run `brew test computwin/tap/computwin` to check the installation.
If another executable comes first on PATH, [check your active version](https://computwin.org/computwin/learning/setup/#upgrade-the-preview).

To upgrade the preview, run `brew update` followed by `brew upgrade computwin/tap/computwin`.

Try the [nine examples and agent prompts](https://computwin.org/computwin/learning/runnable-examples/) with Python 3.9 or later.

```sh
ct="$(brew --prefix computwin)"
python3 "$ct/share/computwin/examples/quickstart/run.py" outage --json
```

For Linux, follow the [source setup](https://computwin.org/computwin/learning/setup/).
[Source](https://github.com/CompuTwin/computwin) · [Releases](https://github.com/CompuTwin/computwin/releases)
