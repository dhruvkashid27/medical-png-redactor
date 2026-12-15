# Medical PNG Redactor

A local Python CLI for reviewing and covering text burned into a single medical PNG. Use `scan` to inspect the regions the program found, then `redact` to write an image with solid black boxes over the regions it marks sensitive.

### Try the synthetic example

After [setting up the project](setup.md), run these commands in the cloned repository with its virtual environment active:

```shell
redactor scan demo.png -o review-scan.png
redactor redact demo.png -o review-redacted.png
```

| Input | Scan preview | Redacted image |
| --- | --- | --- |
| ![Synthetic input with fictional identifiers and a CHEST PA label](demo.png) | ![Red outlines around identifiers and a green outline around CHEST PA](demo-scan.png) | ![Identifiers covered by black boxes with CHEST PA still visible](demo-redacted.png) |

The hollow outlines leave text readable. Green means a detected region matched a known view label. Red means the region will be covered, including text the system could not confidently recognize. In this example, the name, email and record number are covered while `CHEST PA` is preserved.

### Using your own PNG

By default, the commands write `<stem>-scan.png` and `<stem>-redacted.png` beside the input. Use `-o` to choose a fresh filename. For an identifier OCR missed, add a rectangle in pixel coordinates. Apply the same box to both commands if you want to preview the final mask.

```shell
redactor scan input.png --box 12 18 250 60
redactor redact input.png --box 12 18 250 60
```

**Review every output before sharing.** A debug scan still contains the original visible text. OCR can miss small or rotated lettering, handwriting and codes. Passing the synthetic tests does not establish that a patient image is anonymous.

This version handles single-frame PNGs. Multi-page PDF support is planned. See [setup and verification](setup.md) and [architecture and classification rules](architecture.md).
