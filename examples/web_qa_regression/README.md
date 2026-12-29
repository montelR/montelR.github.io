# Fictional two-tab inventory browser regression

This invented, same-origin HTML/JS fixture models a historical class of stale-write bug. It is **not** Reseller Batch Ledger code, a captured product defect, or buyer data. The negative control intentionally demonstrates data loss; the corrected mode refuses the obsolete draft. The test also checks exact preservation of the newer item name, reviewed note and stock, a normal current-revision save, and delayed/out-of-order read completion.

## Reproduce

With Python 3 and Playwright 1.62.0 (`pip install -r examples/web_qa_regression/requirements.txt`), use system Chromium or run `python3 -m playwright install chromium`. Set `CHROMIUM_PATH` for a nonstandard browser location:

```sh
python3 -B -m unittest discover -s examples/web_qa_regression -v
```

The tests start a disposable localhost server, open two pages in one isolated browser context and close both. This candidate was run with Chromium 156.0.8078.79 on Debian Linux. Expected: four tests pass. The unsafe negative control passes only when the exact newer record is overwritten by old values; an unexpected safe result or changed data fails the test. The guarded test passes only when the stale save is blocked and the exact newer record remains. No production endpoint or contact provider is used.

Historical Ledger rc.6 unit and hosted-browser counts are separate project evidence. This example is independently reproducible teaching code.
