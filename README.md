# CompuTwin for Homebrew

Install the prebuilt CLI preview on Apple Silicon with macOS 14 or later.

```sh
brew install computwin/tap/computwin
computwin import local
```

[Import your computer, a Kubernetes node pool or a cable sheet](https://computwin.org/computwin/learning/hardware/).
The imports are built into the CLI as of 0.2.0-preview.3. Kubernetes uses your configured kubectl context.
You can [supply your own provider](https://github.com/CompuTwin/computwin/tree/main/examples/import-kit) with `--plugin`.

Use `computwin target brief my-computer/host.graph` to inspect the saved hardware.
Starting in 0.2.0-preview.4, the brief lists cache sizes, line sizes and sharing where known.
[Try the coding agent prompt](https://computwin.org/computwin/learning/hardware/#ask-your-coding-agent).

Run `brew test computwin/tap/computwin` to check the installation.
If the import command is missing, [check which CLI runs](https://computwin.org/computwin/learning/setup/#check-which-cli-runs).

To upgrade the preview, run `brew update` followed by `brew upgrade computwin/tap/computwin`.

Try the [nine examples and agent prompts](https://computwin.org/computwin/learning/runnable-examples/) with Python 3.9 or later.

```sh
ct="$(brew --prefix computwin)"
python3 "$ct/share/computwin/examples/quickstart/run.py" outage --json
```

For Linux, follow the [source setup](https://computwin.org/computwin/learning/setup/).
[Source](https://github.com/CompuTwin/computwin) · [Releases](https://github.com/CompuTwin/computwin/releases)
