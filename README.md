![Two aligned glass panes with a single quotation picked out in amber](assets/cover.jpg)

# Nerva Engine

**[Advanced demo · Perfect on 328 tables. Would you ship it?](https://raoul.pages.dev/nerva-engine#advanced)** · [Recorded measurements](measurement.json)

**[Can you spot the changed number?](#check-the-citation-yourself)** The source says **18 litres**. A draft says **81 litres**. This standalone Python example checks the exact words and location in a fictional record.

<picture>
  <source media="(max-width: 600px)" srcset="assets/example-phone.png">
  <img src="assets/example.png" alt="The local comparison highlights 18 litres in the source while the proposed 81 litres fails at positions 29 through 37.">
</picture>

## Field test

Qwen3 Coder Next recommended a layout rule twice. It looked perfect on 328 familiar tables, yet Python caught 10 regressions on separate control interpretations.

I replayed eight new tables with two intended interpretations each. The layout rule got 8/16. Supplying the intended label gave 16/16. The experiment still held 160 blocks for review.

Try resolving a fare for Elm. Two trips have exact quotations but different fares. The exercise uses the [span verifier](verify.py) on a fictional table. The full evolution experiment remains private.

Run the focused checks from the repository root with Python 3.12.

```sh
python -m unittest discover -s tests -p test_advanced_case.py -v
```

[Read the checks](tests/test_advanced_case.py) · [Scope and limitations](measurement.json)

## Check the citation yourself

Choose **Code → Download ZIP** on GitHub, extract the folder and open `demo.html` in your browser. The [file on GitHub](demo.html) displays the source. The downloaded page works offline.

Switch from **81 litres** to **18 litres**. Now try **Moved span**. Even the right words fail when the selection starts one character early. **Old revision** and **Wrong source** show why matching the words alone is insufficient.

To run the checks yourself, use Python 3.10+ from the repository root. No packages are required.

```sh
python verify.py
python -m unittest discover -s tests -v
python render.py
```

[Read the verifier](verify.py) · [Open the fictional reading](fixtures/reading.json) · [Inspect the boundary cases](tests/test_verify.py) · [Check the rendering tests](tests/test_render.py)

## What counts as a match?

1. Select the trusted document independently of the citation.
2. Check its identifier and edition. A changed edition invalidates the old reference even if those words survived.
3. Validate the range before slicing. Compare the exact text at that position, including spelling and whitespace.

Positions count from zero. The range `[29, 38)` includes positions 29 through 37. Python counts Unicode code points. The `é` before the quotation takes one position here and two bytes in UTF-8. Browser string indices can also differ for emoji.

| Proposed quote | Range | Selected text | Result |
| --- | --- | --- | --- |
| `81 litres` | `[29, 38)` | `18 litres` | Text differs |
| `18 litres` | `[29, 38)` | `18 litres` | Exact match |
| `18 litres` | `[28, 37)` | `␠18 litre` | Text differs |

The display uses `␠` for one leading space. The verifier compares the original characters, including that space.

A repeated phrase can match at either genuine occurrence. The verifier checks the supplied location without searching for a substitute. Its caller must keep each edition immutable and control access to it.

**An exact match confirms what was written and where.** It cannot prove the statement is true, relevant or authorised for reuse. The private engine is separate from this example.
