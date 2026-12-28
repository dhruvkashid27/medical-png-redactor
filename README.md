# Medical document redaction | PDF demo and PNG CLI

[PDF commands](#redact-a-pdf-or-a-folder-of-pdfs) · [JSON examples](#json-examples) · [Benchmark results](#benchmark-results) · [Run the PNG example](#try-the-synthetic-example)

The PDF demo creates two copies of each input. Open `_verify.pdf` to see what the detector selected and why. Open `_redacted.pdf` to check the black masks. The verification copy still displays the original identifiers.

## JSON examples

These examples cover **15 synthetic PDFs** from the [John Snow Labs dataset](https://github.com/JohnSnowLabs/pdf-deid-dataset), files 0–4 from each of Easy, Medium and Hard. Each JSON file contains an array. Use the PDF filename to find the same document across the two runs.

| File | What it contains |
| --- | --- |
| [detection-examples.json](detection-examples.json) | 595 labeled boxes from the OCR-enabled demo across 45 pages |
| [benchmark-per-pdf.json](benchmark-per-pdf.json) | One result per document from the earlier text-only detector |
| [benchmark-summary.json](benchmark-summary.json) | Totals and scores by difficulty and overall for those 15 documents |

### Read a detection

The first box on page 1 of Easy document 0 surrounds a patient name. The export records the class and location without copying the name.

```json
{
  "file": "PDF_Deid_Deidentification_0.pdf",
  "page": 1,
  "labels": ["patient name"],
  "bbox": [412.86, 5.64, 495.11, 20.98]
}
```

Page numbers start at 1. The four coordinates are left, top, right and bottom in PDF points measured from the top-left corner. A scanned line can contain multiple identifiers, so a box can carry several labels. A `review` label means the classification needs a manual check.

To inspect the first page from PowerShell in the repository root, run

```powershell
$boxes = Get-Content .\detection-examples.json -Raw | ConvertFrom-Json
$boxes | Where-Object { $_.file -eq 'PDF_Deid_Deidentification_0.pdf' -and $_.page -eq 1 }
```

## Benchmark results

The earlier detector (`demo_easy.py`, version `b933497495e4`) relied on embedded text. It returned no predictions for the scanned Medium and Hard pages. The newer demo uses OCR for those pages. Its box counts describe what it masked. Ground-truth scores for the OCR version are still pending.

| Text-only baseline | PDFs | GT | TP | FP | FN | Precision | Recall | F1 | F2 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Easy | 5 | 205 | 203 | 2 | 2 | 99.02% | 99.02% | 99.02% | 99.02% |
| Medium | 5 | 260 | 0 | 0 | 260 | N/A | 0% | 0% | 0% |
| Hard | 5 | 229 | 0 | 0 | 229 | N/A | 0% | 0% | 0% |
| **Overall** | **15** | **694** | **203** | **2** | **491** | **99.02%** | **29.25%** | **45.16%** | **34.05%** |

For example, the baseline matched 40 of 41 ground-truth occurrences in Easy document 1. The age appeared as a number in the prediction and as a phrase in the answer key. That difference counted as one extra prediction (FP) and one missed occurrence (FN).

```json
{
  "level": "Easy",
  "file": "PDF_Deid_Deidentification_1.pdf",
  "pages": 3,
  "text_pages": 3,
  "GT": 41,
  "predictions": 41,
  "TP": 40,
  "FP": 1,
  "FN": 1,
  "precision": 0.97561,
  "recall": 0.97561,
  "F1": 0.97561,
  "F2": 0.97561
}
```

Each prediction can match one ground-truth (GT) occurrence in the same document. The scorer normalizes case, whitespace and surrounding commas and periods. Precision measures the share of predictions that matched (TP). Recall measures the share of GT occurrences found. F1 balances both. F2 gives missed occurrences four times the weight of extra predictions. Overall scores use pooled counts. JSON scores range from 0 to 1, with `null` for undefined precision.

## Redact a PDF or a folder of PDFs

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

## PNG commands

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

See [setup and verification](setup.md) and [architecture and classification rules](architecture.md).
