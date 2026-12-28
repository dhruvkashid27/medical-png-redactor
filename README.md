# Medical PNG Redactor

A local Python CLI for reviewing and covering text burned into a single medical PNG or a multi-page PDF. Use `scan` to inspect the regions the program found, then `redact` to write an image with solid black boxes over the regions it marks sensitive.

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

### Redact a PDF or a folder of PDFs

These PDF commands use the local demo build with the PDF-enabled `cli.py`, `pdf_batch.py`, `pdf_redactor.py`, and PyMuPDF. The current GitHub code supports PNGs only.

Open PowerShell in the demo project root. Choose one of the following examples and replace the sample paths with your own.

**Interactive prompt** — Run the command, then enter a file or folder path at `PDF file or folder:`.

```powershell
.\.venv\Scripts\python.exe cli.py
```

**Single PDF** — Pass the file path directly. Quotes allow spaces in the path.

```powershell
.\.venv\Scripts\python.exe cli.py ".\Demo PDFs\patient.pdf"
```

**Folder** — Process all PDFs directly inside the folder. The CLI skips subfolders and previously generated `_redacted.pdf` and `_verify.pdf` files.

```powershell
.\.venv\Scripts\python.exe cli.py ".\Demo PDFs"
```

Each successful input produces two files beside the original. For `patient.pdf`, you get

- `patient_redacted.pdf` with black masks over detected sensitive information.
- `patient_verify.pdf` with the original text visible and boxes labeled by class, such as patient name, DoB, doctor, or address.

The CLI uses OCR on scanned pages. Check the verification copy for missed identifiers and boxes labeled `review` before sharing the redacted copy. If either output already exists, the CLI skips that input. Move the previous pair before rerunning it.

### Run PDF scan and redaction separately

```shell
redactor scan study.pdf
redactor redact study.pdf
```

Each output is a single image-only PDF. Review the scan locally because the text remains visible there. Rasterization uses 144 DPI and preserves displayed page sizes and order. A page without any detected text stops the run for review. To cover a missed region on page 2, add `--page-box 2 LEFT TOP RIGHT BOTTOM` in rendered pixels (two pixels per PDF point). A plain `--box` applies to every page. Existing output files are protected.

See [setup and verification](setup.md) and [architecture and classification rules](architecture.md).
