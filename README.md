# ai-experience-design-tokens

Design tokens and a WCAG 2.1 AA contrast check for my AI experience portfolio: colors as code, verified in light and dark mode.

Standards as code, built from work already done: the color tokens of the
Pfizer portfolio, with a script that verifies them against
WCAG 2.1 AA criterion 1.4.3 Contrast (Minimum) — normal text 4.5:1,
large text 3:1.

## Files

- `tokens.json` — the tokens in W3C design-tokens format, plus the
  contrast checks, the WCAG thresholds, one retired token, and a list
  of tokens that could not be verified yet.
- `check_contrast.py` — reads `tokens.json`, computes every declared
  pair's contrast ratio from the token values, prints PASS/FAIL.
  Python standard library only. Run it with `python3 check_contrast.py`.

## What is verified

Only colors recorded in the portfolio's own build history are in here:

- `blue.700` `#003DA5` — deep blue for small text in light theme. It
  replaced the old cyan in the November 20, 2026 contrast fix, with a
  recorded ratio of 9.50:1 on the light background. The script
  recomputes it from the hex values: 9.50:1, PASS.
- `navy.900` `#002A72` — dark navy background behind the prompt
  labels, recorded in the same fix.
- `cyan.500` `#0093d0` — retired. The light-mode small-text cyan that
  did not meet 4.5:1 (computed here at 3.45:1 on white) and was
  replaced by `blue.700`. Kept as the before/after record of the
  standard, not as a current token.

## What is NOT in here yet

The full palette could not be established from the record, so nothing
was guessed:

- The dark theme palette (background, surface, text, muted, accent):
  no dark hex values are recorded anywhere.
- `--ink-3`, the WCAG note text: measured 5.01:1 in light and 5.97:1
  in dark (December 2, 2026 verification), but its hex was never
  recorded.
- The light cyan in the call panel: recorded 6.69:1, hex not recorded.

To complete the file, read the palette from the portfolio source
(`artifact.inspect` on `portfolio-pfizer` once its current edit
finishes), add the tokens, add their pairs to `checks`, and rerun the
script. The script will compute the ratios; nothing in it is
hardcoded as passing.

## Destination

These files belong in a new public repo, `ai-experience-design-tokens`,
with the About text above. They do not belong in the `sofia-muse` repo.
