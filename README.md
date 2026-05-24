# Claude Computer Use — Demo

A minimal, framework-free demonstration of Anthropic's **Computer Use** API. Around 100 lines of Python that let Claude see your screen and control your mouse and keyboard — no LangChain, no agent framework, just the official `anthropic` SDK plus `pyautogui` and `Pillow`.

Companion code for the YouTube video **"Bilgisayarımı Claude'a verdim (computer & browser use)"** — applying Anthropic's official Best Practices to fix the three most common Computer Use problems: **resolution mismatch, context bloat, and wrong model selection.**

---

## What's Inside

| File | Purpose |
|------|---------|
| `youtube_demo.py` | Full agent loop — Claude opens YouTube, searches, plays the first result |
| `right_way.py` | Resolution-correct click demo (downsampled image, scaled coordinates) |
| `wrong_way.py` | Same task without resolution handling — shows where the click drifts |
| `target.html` | Test page used by `right_way.py` and `wrong_way.py` |
| `validate_api.py` | Sanity check: confirms your API key works before running demos |
| `test_mouse.py` | Confirms macOS Accessibility permission for `pyautogui` |
| `presentation.html` | Slide deck shown in the video |
| `loop-animation.html` | Animated visualization of the 4-step agent loop (capture → send → read → act) |
| `coordinate-animation.html` | How Claude returns pixel coordinates |
| `resolution-animation.html` | How resolution × layout density compound into wrong clicks |
| `vibe-prompt.html` | Reference prompt you can give Claude Code if you're a non-coder |

---

## Setup

```bash
git clone https://github.com/selmakcby/claude-computer-demo.git
cd claude-computer-demo

python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env
# Open .env and replace the placeholder with your real Anthropic API key
```

Get an API key at [console.anthropic.com](https://console.anthropic.com).

---

## macOS Permissions (required)

`pyautogui` cannot control your mouse without these. Grant them once per terminal app:

1. **System Settings → Privacy & Security → Screen Recording** — enable for your terminal (Terminal / iTerm / VS Code terminal — whichever you run the scripts from).
2. **System Settings → Privacy & Security → Accessibility** — enable the same terminal here.

Then quit and reopen the terminal. Run `python3 test_mouse.py` to confirm — the cursor should move on its own.

---

## Running the Demos

**1. Verify your API key**

```bash
python3 validate_api.py
```

**2. Resolution demo (wrong vs right)**

```bash
open target.html   # opens the test page in your default browser
```

Bring the browser to the front, then in your terminal:

```bash
python3 wrong_way.py   # click drifts off the button — no resize, coordinates misalign
python3 right_way.py   # click lands on the button — image downsampled, coordinates scaled
```

Refresh the page (`Cmd+R`) between runs to clear the previous click feedback.

**3. Full agent loop (YouTube)**

```bash
# Open Chrome on a blank tab, foreground, then:
python3 youtube_demo.py
```

You have 3 seconds to bring Chrome to the front. Claude will then take over: search YouTube, click the first result, and stop once a video starts. Typical run: 6–12 turns, ~1–2 minutes, $0.10–$0.30 in API costs.

**Emergency stop:** flick your mouse to the top-left corner (pyautogui FAILSAFE) or press `Ctrl+C` in the terminal.

---

## What This Demo Fixes (Anthropic's Best Practices)

1. **Resolution sweet spot** — `wrong_way.py` sends the raw screenshot; the API silently downsamples it, and the coordinates the model returns no longer match the screen. `right_way.py` resizes to `1280×720` *before* sending, then scales coordinates back up. Anthropic's docs recommend keeping the input between **1280 and 1568 pixels wide** — below loses detail, above wastes tokens.
2. **Prompt before image** — the user text must come *before* the screenshot in the message content, so the model knows what it's looking for as it reads the image.
3. **Model routing** — don't put Opus on every turn. Sonnet handles clicks and typing well; Haiku is enough for simple actions; reserve Opus for genuine planning.
4. **Context management** — for long tasks, prune old screenshots. Anthropic's `context-management` beta header lets the server keep only the most recent N tool results, preventing token bloat.

---

## Stack

- `anthropic` ≥ 0.39 — official SDK
- `pyautogui` ≥ 0.9.54 — mouse / keyboard automation
- `Pillow` ≥ 10.0 — screenshot capture and resize
- `python-dotenv` ≥ 1.0 — load API key from `.env`

No LangChain, no agent framework, no MCP. The whole loop is around 100 lines.

---

## Troubleshooting

| Symptom | Fix |
|---------|-----|
| `ImageGrab` returns an empty/black image | Screen Recording permission missing |
| `pyautogui` doesn't move the mouse | Accessibility permission missing |
| `ANTHROPIC_API_KEY not found` | Create `.env` from `.env.example`, then `source .venv/bin/activate` |
| `right_way.py` still drifts | Retina scaling — print and verify the logical / physical sizes returned by `pyautogui.size()` and `ImageGrab.grab().size` |
| Beta header rejected | Anthropic may have updated the API — check the current `betas=` and `tool.type` values against the docs |

---

## License

MIT
