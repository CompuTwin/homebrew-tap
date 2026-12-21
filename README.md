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

## How the tap works

The first install command uses Homebrew's [tap naming convention](https://docs.brew.sh/Taps).
Homebrew maps `computwin/tap` to this GitHub repository, adds the tap if needed
and reads [Formula/computwin.rb](Formula/computwin.rb). The formula points to
the versioned CLI archive in [CompuTwin releases](https://github.com/CompuTwin/computwin/releases).
Homebrew verifies the SHA-256 before installation.

### Maintainers

[Update CompuTwin](https://github.com/CompuTwin/homebrew-tap/actions/workflows/update.yml)
checks for releases at 17 and 47 minutes past the hour. It includes stable
and preview tags, compares version numbers numerically and ignores drafts.
A stable release supersedes a preview of the same version. The job rejects
downgrades and changed checksums for an existing version.

For a new release the tap verifies the archive and checksum file against
GitHub's asset digests. The [release build](https://github.com/CompuTwin/computwin/blob/main/docs/releasing.md)
installs and tests the candidate on its Apple silicon runner. The tap reuses
that test only if GitHub Actions published the release and the SHA-256 of
the entire proposed formula matches the one recorded in its release notes.
Otherwise a separate read-only Mac job must install and test the proposed
update. Only then can a separate job commit the URL, version and SHA-256.
The workflow uses this repository's own GitHub token.

To test immediately use **Run workflow** on `main`. It checks even the current
formula's archive and checksum. Select **Repeat the Homebrew installation**
to repeat the test on another Mac. Select **Commit a newer release** to
allow an update, or run

```sh
gh workflow run update.yml -R CompuTwin/homebrew-tap --ref main -f apply=true
```

GitHub can [delay scheduled jobs or disable them after 60 days of repository inactivity](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule).
If disabled, re-enable the workflow and run it manually. If validation fails,
inspect the run and correct the release with a new version. For local tests run
`python3 -B scripts/test_update.py` at the root of this tap.
