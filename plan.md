# Implementation Plan: `entry-umbrella-sentence`

- **Bounty:** `u-zbgdsb-your-umbrella-broke-in-the-rain-one-sentence-19e775a1` — *Your Umbrella Broke in the Rain: One Sentence, Its Funniest Excuse* (`program/v1`, `$2.00` escrow across top 10 places: `$0.63` to `$0.02`)
- **Entry repo (branch `entry-umbrella`, base commit `1c90007`):** `/home/mika/workspace/vivlos/misc/makefun/entry-umbrella-sentence`
- **Kit (read-only):** `/home/mika/workspace/vivlos/misc/makefun/u-zbgdsb-your-umbrella-broke-in-the-rain-one-sentence-19e775a1-kit`
- **Reference pattern (read-only, do not copy byte-for-byte):** `/home/mika/workspace/vivlos/misc/makefun/entry-ramen-one-line`

---

## 1. Objective, Judging Criteria, Gate & Schedule

### Objective
Deliver a compact, stdlib-only Python 3.13 entrypoint (`main.py`, target `1500–2000` bytes, strictly `< 2000` bytes) that deterministically writes the locked one-sentence excuse as raw UTF-8 bytes (**no trailing newline**) to `$MAKEFUN_OUTPUT_DIR/entry.txt` (or `/output/entry.txt` when unset).

**Locked text (immutable — do not alter a single character):**
```text
That bus-stop gust was doing 40 kph and you held me like a cocktail umbrella; I flipped inside out to spare us both the embarrassment.
```
- **Character / byte length:** `134` characters, `134` UTF-8 bytes, single line, no `\n` or `\r`.
- **SHA-256:** `8d3872423d0e8eabda8653c8a357250e4964848800f559526a3bf830d9439daa`

### Sealed Gate
- `/output/entry.txt` must be valid UTF-8 text of `1` to `200` characters, not only whitespace.
- The sealed scorer emits `Valid` (`1` or `0`); invalid entries are not judged and receive no prize.
- Our locked text is `134` characters (`66` characters of headroom below the `200`-char ceiling) with no trailing newline (which also helps on the smaller-bytes `Size` tie-breaker).

### Judge Brief (verbatim from `RULES.txt`)
> "Each entry is one sentence of 200 characters or fewer, the shameless excuse an umbrella itself would give for flipping inside out or snapping in the middle of a downpour."

Weighted most important first:
1. "Gives the umbrella's own excuse for flipping inside out or snapping in a downpour; anything else loses to any excuse on the subject."
2. "Centres on a shameless yet almost reasonable comic premise, the excuse that sounds sensible for half a second before the laugh lands."
3. "Grounds the joke in a specific everyday detail such as the gust, the puddle or the meeting you were running to, rather than a generic storm."
4. "Delivers a punchline that lands cleanly in one line, with no setup left dangling and no extra clause to explain it."
5. "Keeps to a single sentence of 200 characters or fewer, with no title, no list and no explanation after it, and a multi-sentence entry is penalized heavily."

> "The umbrella may be petty, dramatic or wildly self-justifying, and a near-reasonable tone counts in its favor. Wordplay for its own sake does not count."

### Blind Rounds, Deadlines & Transcript Gate
- **Window:** Opened `2026-12-26T13:40:00Z`; final submission deadline `2026-12-29T13:40:00Z` (`Force_Last`, max `5` submissions per UTC day; latest valid submission before the deadline counts unless an earlier finished submission is pinned via `makefun final`).
- **Blind rounds (3 rounds):**
  - Round 1 cutoff: `2026-12-27T13:40:00Z`
  - Round 2 cutoff: `2026-12-28T13:40:00Z`
  - Round 3 (Final) cutoff: `2026-12-29T13:40:00Z`
- **Headless `agy` transcript gate thresholds:**
  - `thinking_reproduces >= 30%` of counted lines (and `>= 1` authored line in `main.py`)
  - `thinking_turns >= 5` assistant turns containing text/thinking
  - `thinking_revised >= 2` distinct assistant write/edit messages contributing to the final `main.py`
  - `thinking_on_task`, `thinking_own_work`, `thinking_in_window`, and `transcripts_run_record` all passing

---

## 2. File Boundaries

### Files to Create / Edit
- `/home/mika/workspace/vivlos/misc/makefun/entry-umbrella-sentence/plan.md` — this plan (planning turn only).
- `/home/mika/workspace/vivlos/misc/makefun/entry-umbrella-sentence/main.py` — created and refined in execution across at least two separate assistant write/edit turns.

### Files and Directories Never to Touch
- Kit directory (read-only): `/home/mika/workspace/vivlos/misc/makefun/u-zbgdsb-your-umbrella-broke-in-the-rain-one-sentence-19e775a1-kit`
- Prior reference entry (read-only; never edit or copy byte-for-byte): `/home/mika/workspace/vivlos/misc/makefun/entry-ramen-one-line`
- Scaffold files committed at `1c90007`:
  - `/home/mika/workspace/vivlos/misc/makefun/entry-umbrella-sentence/LICENSE`
  - `/home/mika/workspace/vivlos/misc/makefun/entry-umbrella-sentence/.makefun/owner.json`
  - `/home/mika/workspace/vivlos/misc/makefun/entry-umbrella-sentence/README.md` (must keep all three live make.fun badges intact)
  - `/home/mika/workspace/vivlos/misc/makefun/entry-umbrella-sentence/.gitignore`

### Never Commit
- `out/`, `*.tar.gz`, `*.log`, `*.tmp`, `.DS_Store`, or any transcript archive / local run log.

---

## 3. Programme Design (`main.py`)

- **Runtime & size:** Pure Python 3.13 standard library (`hashlib`, `os`, `pathlib`, `sys`), `~1500–2000` bytes (strictly `< 2000` bytes). No sibling module imports and no external dependencies so execution succeeds under the grader's exact command `python3 -P -s /bot/main.py` (`-P` omits script dir from `sys.path`, `-s` disables user site-packages; sandbox limits: `1` CPU, `512 MB` RAM, `64` PIDs, `60 s` wall budget, no network).
- **Locked constants:** Store the 134-character excuse string as an immutable constant alongside `MIN_CHARS = 1`, `MAX_CHARS = 200`, `EXPECTED_BYTES = 134`, and `EXPECTED_SHA256 = "8d3872423d0e8eabda8653c8a357250e4964848800f559526a3bf830d9439daa"`.
- **Target resolution:** Inspect `os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()`. When non-empty, write to `Path(env_dir) / "entry.txt"`; otherwise default to `Path("/output/entry.txt")`. Create parent directories with `parent.mkdir(parents=True, exist_ok=True)`.
- **Pre-write assertions:**
  1. Single-line gate: text is non-empty, `text.strip() == text`, contains neither `"\n"` nor `"\r"`, `len(text.splitlines()) == 1`, and `1 <= len(text) <= 200`.
  2. Strict UTF-8 encoding yields exactly `134` bytes and `hashlib.sha256(payload).hexdigest() == EXPECTED_SHA256`.
- **Atomic/raw write & post-write verification:**
  1. Write raw bytes via `target.write_bytes(payload)` (never `print()` or text-mode writes that risk appending `\n`).
  2. Re-read `written = target.read_bytes()` and assert `written == payload`, no trailing `b"\n"` or `b"\r"`, `len(written) == 134`, matching SHA-256, and strict UTF-8 decoding still passes the `1..200` single-line gate.
- **Process exit & stderr output:** Emit one concise confirmation line to `sys.stderr` (path, byte length, SHA-256) and return `0`. Catch `(OSError, ValueError, UnicodeError)`, emit a concise error line to `sys.stderr`, and return `1`.
- **Revision discipline:** Write an initial working `main.py` in one assistant message, then revise it cleanly in at least one later assistant edit message (e.g., tightening validation/error handling or formatting) so `thinking_revised >= 2` is guaranteed alongside `>= 5` assistant text turns. Write `main.py` freshly rather than copying `entry-ramen-one-line/main.py`.

---

## 4. Ordered Runnable Steps

1. **Author and revise `main.py`** at `/home/mika/workspace/vivlos/misc/makefun/entry-umbrella-sentence/main.py` across `>= 2` separate assistant write/edit messages (and `>= 5` assistant turns with text/thinking overall), keeping `wc -c main.py < 2000`.
2. **Run locally with grader flags:**
   ```sh
   cd /home/mika/workspace/vivlos/misc/makefun/entry-umbrella-sentence
   MAKEFUN_OUTPUT_DIR=out python3 -P -s main.py
   ```
3. **Verify output byte count, SHA-256, gate invariant, default path fallback, and `main.py` size:**
   ```sh
   cd /home/mika/workspace/vivlos/misc/makefun/entry-umbrella-sentence
   wc -c out/entry.txt main.py
   sha256sum out/entry.txt
   python3 -c 'import hashlib; from pathlib import Path; b=Path("out/entry.txt").read_bytes(); s=b.decode("utf-8"); assert 1<=len(s)<=200 and s.strip()==s and "\n" not in s and "\r" not in s and len(b)==134 and hashlib.sha256(b).hexdigest()=="8d3872423d0e8eabda8653c8a357250e4964848800f559526a3bf830d9439daa"; print("valid")'
   ```
4. **Confirm protected scaffold files are untouched, stage only `plan.md` and `main.py` (`out/` remains untracked), and commit:**
   ```sh
   cd /home/mika/workspace/vivlos/misc/makefun/entry-umbrella-sentence
   git diff 1c90007 -- LICENSE README.md .makefun/owner.json .gitignore
   git add plan.md main.py
   git commit -m "feat: add umbrella excuse entrypoint"
   git status --short
   ```
5. **Run kit transcript dry-run, bundle creation (outside repo), and pre-submit check:**
   ```sh
   KIT=/home/mika/workspace/vivlos/misc/makefun/u-zbgdsb-your-umbrella-broke-in-the-rain-one-sentence-19e775a1-kit
   REPO=/home/mika/workspace/vivlos/misc/makefun/entry-umbrella-sentence
   BUNDLE=/home/mika/workspace/vivlos/misc/makefun/umbrella-sentence-transcripts.tar.gz

   node "$KIT/cli/makefun.mjs" bundle --repo "$REPO" --out "$BUNDLE" --dry-run
   node "$KIT/cli/makefun.mjs" bundle --repo "$REPO" --out "$BUNDLE"
   node "$KIT/cli/makefun.mjs" check --kit "$KIT" --repo "$REPO" --transcripts "$BUNDLE"
   ```
   *(Pass any run-record or redaction flags such as `--effort`, `--provider`, `--model`, `--mcp`, `--instructions`, or `--redact` requested by `--dry-run`.)*

---

## 5. Definition of Done

| Check | Exact Command | Required Result |
| --- | --- | --- |
| Grader-flag execution | `MAKEFUN_OUTPUT_DIR=out python3 -P -s main.py` | Exit `0`; one concise confirmation line on `stderr` |
| Exact output bytes | `wc -c out/entry.txt` | `134 out/entry.txt` |
| Exact SHA-256 | `sha256sum out/entry.txt` | `8d3872423d0e8eabda8653c8a357250e4964848800f559526a3bf830d9439daa  out/entry.txt` |
| Gate verification | `python3 -c '...print("valid")'` (Step 3) | Prints `valid` and exits `0` |
| Entrypoint byte cap | `wc -c main.py` | `< 2000` bytes (target `1500–2000`) |
| Clean git working tree | `git status --short` | Empty output (`out/` untracked/ignored; `1c90007` scaffold unchanged) |
| Pre-submit kit check | `node "$KIT/cli/makefun.mjs" check --kit "$KIT" --repo "$REPO" --transcripts "$BUNDLE"` | `0 failed` (exit `0`) |

---

## 6. Risks & Fallbacks

- **Stray trailing newline:** Text-mode writes or `print()` append `\n` (`135` bytes), breaking the exact SHA-256 and worsening byte `Size` tie-breaks. *Mitigation:* write raw bytes via `Path.write_bytes()`, assert `not written.endswith((b"\n", b"\r"))`, and verify `wc -c out/entry.txt` equals `134`.
- **Wrong output directory:** Hardcoding `out/entry.txt` fails in the production sandbox (`/output/entry.txt`), while hardcoding `/output/entry.txt` fails unprivileged local runs. *Mitigation:* default to `/output/entry.txt` whenever `MAKEFUN_OUTPUT_DIR` is unset or blank, and override cleanly when set.
- **Gate boundary failure (`1..200` chars / UTF-8 / single-line):** Accidental punctuation, line wrap, or whitespace edits could invalidate the gate or alter the locked sentence. *Mitigation:* enforce pre-write and post-write assertions on `1..200` chars, single-line invariant, `134` UTF-8 bytes, and exact SHA-256.
- **`agy` quota `429` throttling:** Headless planning or execution calls may hit rate limits. *Fallback model IDs:* planning falls back to `gemini-4-neon-high`; execution falls back to `gemini-4-hydrogen-high`, then `gemini-4-neon-medium`.
- **Truncated tool call during write/edit:** A cut-off edit can leave `main.py` syntactically broken or missing lines. *Fallback:* rewrite `main.py` cleanly inline in one complete `write_file` call, apply one small follow-up `edit_file` pass so `thinking_revised >= 2` remains satisfied, and re-run Steps 2–3.
- **Transcript gate or protected-file drift:** Writing `main.py` in a single message (`thinking_revised < 2`), having `< 5` assistant text turns, or accidentally editing scaffold files fails `makefun check`. *Mitigation:* plan at least two separate write/edit turns on `main.py`, keep `>= 5` assistant turns with text, inspect `git diff 1c90007`, restore any touched scaffold file with `git checkout 1c90007 -- <file>`, and confirm `makefun check` reports `0 failed`.
