# Raghava's AI Assistant: notes for Claude Code

Raghava's AI Assistant is a voice and screen agent for macOS. The assistant is called **Erick**, and its command is `erick`. You talk, it watches the screen and clicks, types and opens apps. Any model works: OpenAI, Anthropic, Gemini, OpenRouter, the ChatGPT plan through the Codex CLI, or a local model (Ollama, LM Studio). The owner is Raghava, who develops it on his Mac with Claude Code.

It is a renamed copy of **Freefall** (https://github.com/walidboulanouar/freefall, MIT), taken at upstream commit `7709dd5` (15 Dec 2026). The git history is kept. The renames and the new logo are the commits on top, and the `upstream` remote points to the original repo.

## How it fits together

- `app/`: native macOS menu-bar app in Swift (SwiftPM, no Xcode project, no third-party Swift packages). Targets: `ErickCore`, `ErickClient`, `ErickApp`, `erick-client` (headless CLI), `FixtureApp` (test target app).
- `src/erick/`: the Python "brain". It holds the planner and decision models, the safety gate, the executor and the providers. The app starts it and talks to it over a local WebSocket (`ws://127.0.0.1:8765/v1/session`).
- `clients/`: Rust clients for Windows and Linux (shared `core` plus one crate per OS). These are experimental and not needed on the Mac.
- `protocol/erick-protocol.v1.json`: the wire protocol between the app/clients and the brain. Change it first, then the brain and the clients.
- `tests/`: Python tests. `app/Tests/`: Swift tests.
- `docs/`: upstream's GitHub Pages marketing site, renamed by find-and-replace (see the first-session list).

## Names

| Thing | Value |
| --- | --- |
| Name shown to the user (Info.plist `CFBundleDisplayName`, welcome screen, Settings > About, logo subtitle) | Raghava's AI Assistant |
| The assistant's name (app bundle, menu bar, prompts: "You are Erick") | Erick (`Erick.app`) |
| Command / Python package | `erick` (`.venv/bin/erick`, `src/erick`) |
| Bundle id, Keychain service | `ai.erick.app` |
| Env vars | `ERICK_*` (any Config field works as `ERICK_<FIELD>`) |
| User data | `~/.erick/`, `~/Library/Application Support/Erick/` |
| Rust crates | `erick-client-core`, `erick-linux`, `erick-windows` |
| Repo / folder name | `raghava-ai-assistant` |

The mapping from upstream is FREEFALL → ERICK, Freefall → Erick, freefall → erick, applied to every text file and path. `LICENSE` is unchanged on purpose: MIT requires keeping the original copyright notice. Do not edit it.

## Logo

The mark is a rounded "E" whose three arms have different lengths, like voice levels. A teal-to-violet gradient runs across it, and an amber dot after the middle arm is the "listening" light. The app icon puts the mark on a night-blue rounded square.

- **Source of truth:** `scripts/make_logo.py`. The geometry is in `MARK` on a 100 × 100 grid, and the colours are the constants below it. It writes:
  - the app icon `app/Resources/AppIcon.icns` (and a preview in `assets/logo/erick-app-icon.png`);
  - the SVG marks `assets/logo/erick-mark.svg`, `docs/favicon.svg` and `clients/linux/packaging/erick.svg`;
  - with `--wordmark-font`, the wordmarks `assets/erick-logo-{light,dark}.png` (also copied into `docs/assets/`) and `docs/og.png`.
- **Rebuild:** `.venv/bin/python scripts/make_logo.py --wordmark-font <bold font>`. The shipped files used Inter Display Bold.
- **The Swift app draws the same mark in code.** `BrandMark`, `ErickEShape` and `ErickDotShape` in `app/Sources/ErickApp/Components.swift` are used in the popover header, Settings > About, Share and the welcome screen. `StatusIcon` in `app/Sources/ErickApp/main.swift` is the menu-bar icon: a template "E" whose dot turns amber while a task runs or the mic is on. Keep both in step with `MARK`.
- The on-screen pointer companion (`DropShape`/`BuddyView` in `app/Sources/ErickClient/UI/BuddyViews.swift`) is not the logo. It still has upstream's drop shape, because it works as a cursor.

## Commands

```bash
make app            # .venv brain + app/build/Erick.app (scripts/install.sh)
make app-stable     # same, signed with a local identity so macOS keeps permissions across rebuilds
make open           # open app/build/Erick.app
make doctor         # permissions, keys, models, with fixes in plain words
make demo           # dry run with the scripted demo model, no key, no network
make test           # Python tests, then Swift tests
make test-python    # Python only
make test-swift     # Swift only (app/scripts/test.sh)
make ci             # the full merge gate: lint, schema, tests with coverage, Rust, Swift, security
make fmt            # ruff + cargo fmt
.venv/bin/erick doctor
.venv/bin/erick run --dry-run --text "..." --provider <vendor:model>
```

## First session on the Mac (do these in order)

1. **Build and test the Swift app.** Done on the Mac (16 Dec 2026, Swift 6.4, macOS 26): `make app` builds with no errors, and `make test` passes (Python 1471 passed, 26 skipped; Swift 364 passed). The renames broke nothing. Two fixes came out of it: the running menu-bar icon drew a black "E" that vanished on a dark menu bar (now the label colour, filled as one path; `runningIconStaysVisibleOnLightAndDarkMenuBars` checks it), and the fake `codex` in `tests/test_chatgpt_provider.py` used a `#!<venv python>` shebang, which fails when the checkout path has a space (it is in `untitled folder`).
2. **Look at the logo in place.** Check the Dock/Finder icon, the menu-bar icon in light and dark mode, the welcome screen, the popover header and Settings > About. Raghava may want changes. Make them in `scripts/make_logo.py` and the Swift drawings together.
3. **Grant permissions again.** The new bundle id means macOS treats this as a new app. Use `make app-stable` so the permissions survive rebuilds. Grant Screen Recording, Accessibility, Input Monitoring and Microphone to Erick.app only.
4. **GitHub repo.** Done (16 Dec 2026): the repo is https://github.com/rvasa1/raghava-ai-assistant (public), added as `origin`. The old `YOUR-GITHUB-USER` placeholder is now `rvasa1` in `src/erick/update.py` (`FEED_REPO`), `.github/CODEOWNERS`, `docs/`, `docs/install.sh` and `scripts/rename_upstream.py`. The docs links to "issue #63" (Windows support) point to Freefall's issue, because this repo has no such issue. The `upstream` remote stays pointed at Freefall.
5. **Retake the screenshots.** The UI screenshots in `assets/` (`erick-app-*.png`, `erick-feature-*.png`, `erick-hook-talk-small.gif`) still show the old Freefall name and drop logo. The popover and onboarding shots were taken out of README.md for that reason. Retake them with `app/scripts/ui-shots.sh`, put them back in the README, and delete any that are not used.
6. **Decide about `docs/`.** It is upstream's marketing site, with comparison pages and claims. Rewrite it or delete it before publishing GitHub Pages. Keep `docs/install.sh`, because `tests/test_install_script.py` checks it.

## Rules (from CONTRIBUTING.md; keep them)

1. Tests stay offline: no network and no real input. Use `providers/fake.py`, `decide/fake.py`, `httpx.MockTransport` and synthetic frames.
2. Dry-run stays the default. Anything that injects input goes through `act/executor.py`, the safety gate (`src/erick/safety/gate.py`) and the kill switch (Esc twice).
3. No vendor SDKs. Providers use httpx directly and follow `providers/base.py`. Never put keys in errors or logs.
4. No remote telemetry or analytics, ever. Logs are local JSONL only.
5. Pin exact versions for any new dependency (`pyproject.toml`), and say why it is needed.
6. No secrets in code, tests, fixtures or git history. Keys live in env vars or the login Keychain.

## Security properties to preserve

These were checked in a source review on 16 Dec 2026, which found no malicious code.

- The brain binds to `127.0.0.1` and accepts only WebSocket connections with no Origin header (`origins=[None]` in `src/erick/server/__init__.py`). This stops web pages from connecting to it. Keep that, and never default `--host` to anything but loopback.
- Network traffic goes only to the model and decision providers the user picks. The other calls are GitHub for the opt-in update check, and PyPI and Hugging Face (pinned revisions and hashes) for setup and on-device speech models.
- Updates fail closed: `src/erick/update_keys.json` has no keys, so nothing can be installed through the updater. Only add a feed together with an Ed25519 signing key kept off GitHub.
- The app only touches its own Keychain item (`ai.erick.app`). The ChatGPT-plan provider runs the Codex CLI and never reads its tokens.
- Confirmations for sending, deleting, paying and entering credentials must stay on by default. Screen text is untrusted input to the model (`src/erick/brain/prompt.py`).

## Bringing in upstream fixes

```bash
git fetch upstream
git cherry-pick <commit>          # conflicts are expected where names changed
python3 -I scripts/rename_upstream.py <files that came from upstream>
```

Move any new upstream files whose paths contain `freefall` with `git mv` yourself. Do not run the script on `LICENSE` or on the credit line in README.md.
