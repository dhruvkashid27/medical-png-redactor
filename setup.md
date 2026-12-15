# Setup and verification

Use a fresh clone to reproduce the published example. Install Git and 64-bit CPython 3.12 first. Although the project declares Python 3.10 or newer, its pinned RapidOCR 1.4.4 dependency requires Python below 3.13. Python 3.12 on Windows is the configuration used for verification. Other platforms need compatible OpenCV and ONNX Runtime packages.

```shell
git clone https://github.com/dhruvkashid27/medical-png-redactor.git
cd medical-png-redactor
```

### Windows PowerShell

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python -m pip install .
.\.venv\Scripts\redactor scan demo.png -o review-scan.png
.\.venv\Scripts\redactor redact demo.png -o review-redacted.png
.\.venv\Scripts\python -m unittest -v
```

To use the short `redactor` command in PowerShell, activate the environment with `.\.venv\Scripts\Activate.ps1`. The commands above also work without activation. In VS Code, open the clone as a folder and select its `.venv` using **Python: Select Interpreter**.

### Linux or macOS

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install .
redactor scan demo.png -o review-scan.png
redactor redact demo.png -o review-redacted.png
python -m unittest -v
```

Installation downloads dependencies and installs the `redactor` command. Image processing runs locally using the OCR models packaged with RapidOCR. For a development checkout, install with `python -m pip install -e .` to pick up edits without reinstalling. The dependencies are listed in [requirements.txt](requirements.txt). Some versions are ranges or unpinned, so a later install can resolve different versions.

### Check the result

The five unit tests should pass. Compare the two generated files with `demo-scan.png` and `demo-redacted.png` in the clone. The name, email and record number should be outlined in red or covered in black. The view label should stay readable. Start with new output names on repeat runs because the CLI refuses to overwrite files.

If Python reports a missing `cv2`, run the install and test commands with the same virtual-environment interpreter. If the CLI reports that it found no text, inspect the image and supply a manual `--box` for each region that needs covering.
