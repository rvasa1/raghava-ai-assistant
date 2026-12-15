# Raghava's AI Assistant: notes for Claude Code

Raghava's AI Assistant is a voice and screen agent for macOS. You talk, it watches the screen and clicks, types and opens apps. Any model works: OpenAI, Anthropic, Gemini, OpenRouter, the ChatGPT plan through the Codex CLI, or a local model (Ollama, LM Studio).

It is a renamed copy of **Freefall** (https://github.com/walidboulanouar/freefall, MIT), taken at upstream commit `7709dd5` (15 Dec 2026). The git history is kept. The rename is the commit on top, and the `upstream` remote points to the original repo.

## How it fits together

- `app/`: native macOS menu-bar app in Swift (SwiftPM, no Xcode project, no third-party Swift packages). Targets: `RaghavaCore`, `RaghavaClient`, `RaghavaApp`, `raghava-client` (headless CLI), `FixtureApp` (test target app).
- `src/raghava/`: the Python "brain". It holds the planner and decision models, the safety gate, the executor and the providers. The app starts it and talks to it over a local WebSocket (`ws://127.0.0.1:8765/v1/session`).
- `clients/`: Rust clients for Windows and Linux (shared `core` plus one crate per OS). These are experimental and not needed on the Mac.
- `protocol/raghava-protocol.v1.json`: the wire protocol between the app/clients and the brain. Change it first, then the brain and the clients.
- `tests/`: Python tests. `app/Tests/`: Swift tests.
- `docs/`: upstream's GitHub Pages marketing site, renamed by find-and-replace (see the first-session list).

## Names after the rename

| Thing | Value |
| --- | --- |
| Name shown to the user (Info.plist `CFBundleDisplayName`, welcome screen, Settings > About) | Raghava's AI Assistant |
| Short name everywhere else (app bundle, menu bar, prompts) | Raghava (`Raghava.app`) |
| Bundle id, Keychain service | `ai.raghava.app` |
| Python package / CLI command | `raghava` (`src/raghava`, `.venv/bin/raghava`) |
| Env vars | `RAGHAVA_*` (any Config field works as `RAGHAVA_<FIELD>`) |
| User data | `~/.raghava/`, `~/Library/Application Support/Raghava/` |
| Rust crates | `raghava-client-core`, `raghava-linux`, `raghava-windows` |

The mapping was FREEFALL → RAGHAVA, Freefall → Raghava, freefall → raghava, applied to every text file and path. `LICENSE` is unchanged on purpose: MIT requires keeping the original copyright notice. Do not edit it.

## Commands

```bash
make app            # .venv brain + app/build/Raghava.app (scripts/install.sh)
make app-stable     # same, signed with a local identity so macOS keeps permissions across rebuilds
make open           # open app/build/Raghava.app
make doctor         # permissions, keys, models, with fixes in plain words
make demo           # dry run with the scripted demo model, no key, no network
make test           # Python tests, then Swift tests
make test-python    # Python only
make test-swift     # Swift only (app/scripts/test.sh)
make ci             # the full merge gate: lint, schema, tests with coverage, Rust, Swift, security
make fmt            # ruff + cargo fmt
.venv/bin/raghava run --dry-run --text "..." --provider <vendor:model>
```

## First session on the Mac (do these in order)

1. **Build and test the Swift app.** The rename was done on Linux. There the Python suite (1463 passed, 34 skipped) and the Rust core tests (46 passed) give the same results as before the rename, and the project's own gate checks (leaks, pins, workflows) pass. Swift could not be compiled there. Run `make app` and then `make test`, and fix anything the rename broke.
2. **Grant permissions again.** The new bundle id means macOS treats this as a new app. Use `make app-stable` so the permissions survive rebuilds. Grant Screen Recording, Accessibility, Input Monitoring and Microphone to Raghava.app only.
3. **Replace the `YOUR-GITHUB-USER` placeholder** once Raghava has a GitHub repo. Ask him for his username. It appears in `src/raghava/update.py` (`FEED_REPO`), `.github/CODEOWNERS`, `docs/` and `docs/install.sh`. Then add his repo as `origin` and push. The `upstream` remote stays pointed at Freefall.
4. **The images still show the old Freefall name.** This affects the screenshots and logos in `assets/`, `docs/assets/` and `docs/og.png`. The app icon is a drop shape with no text, so it is fine. Regenerate the UI screenshots with `app/scripts/ui-shots.sh`, or remove the images from README.md.
5. **Decide about `docs/`.** It is upstream's marketing site, with comparison pages and claims. Rewrite it or delete it before publishing GitHub Pages. Keep `docs/install.sh`, because `tests/test_install_script.py` checks it.
6. Optional: the menu-bar popover header (`app/Sources/RaghavaApp/PopoverView.swift`) still says "Raghava". Use the full name there if Raghava wants it.

## Rules (from CONTRIBUTING.md; keep them)

1. Tests stay offline: no network and no real input. Use `providers/fake.py`, `decide/fake.py`, `httpx.MockTransport` and synthetic frames.
2. Dry-run stays the default. Anything that injects input goes through `act/executor.py`, the safety gate (`src/raghava/safety/gate.py`) and the kill switch (Esc twice).
3. No vendor SDKs. Providers use httpx directly and follow `providers/base.py`. Never put keys in errors or logs.
4. No remote telemetry or analytics, ever. Logs are local JSONL only.
5. Pin exact versions for any new dependency (`pyproject.toml`), and say why it is needed.
6. No secrets in code, tests, fixtures or git history. Keys live in env vars or the login Keychain.

## Security properties to preserve

These were checked in a source review on 16 Dec 2026, which found no malicious code.

- The brain binds to `127.0.0.1` and accepts only WebSocket connections with no Origin header (`origins=[None]` in `src/raghava/server/__init__.py`). This stops web pages from connecting to it. Keep that, and never default `--host` to anything but loopback.
- Network traffic goes only to the model and decision providers the user picks. The other calls are GitHub for the opt-in update check, and PyPI and Hugging Face (pinned revisions and hashes) for setup and on-device speech models.
- Updates fail closed: `src/raghava/update_keys.json` has no keys, so nothing can be installed through the updater. Only add a feed together with an Ed25519 signing key kept off GitHub.
- The app only touches its own Keychain item (`ai.raghava.app`). The ChatGPT-plan provider runs the Codex CLI and never reads its tokens.
- Confirmations for sending, deleting, paying and entering credentials must stay on by default. Screen text is untrusted input to the model (`src/raghava/brain/prompt.py`).

## Bringing in upstream fixes

```bash
git fetch upstream
git cherry-pick <commit>          # conflicts are expected where names changed
python3 -I scripts/rename_upstream.py <files that came from upstream>
```

Move any new upstream files whose paths contain `freefall` with `git mv` yourself. Do not run the script on `LICENSE` or on the credit line in README.md.
