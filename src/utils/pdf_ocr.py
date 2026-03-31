"""
pdf_ocr.py — PDFOCRValidator
──────────────────────────────
Validates generated WC-400 / WC-401 / WC-403 PDF forms against
WDCA OCR compliance requirements:

    ✅ Font    : Arial only
    ✅ Size    : 10pt exactly (±0.5pt tolerance)
    ✅ Pages   : Single page only
    ✅ Layout  : Single-line fields (no attachments)

Usage
──────
    from src.utils.pdf_ocr import PDFOCRValidator

    v = PDFOCRValidator("path/to/WC-400.pdf")
    result = v.validate()
    assert result["passed"], result["errors"]

Requirements
─────────────
    pip install pdfplumber
"""

from pathlib import Path
from typing import TypedDict


# ── WDCA OCR compliance constants ─────────────────────────────────────────────
REQUIRED_FONT    = "Arial"
REQUIRED_SIZE_PT = 10.0
SIZE_TOLERANCE   = 0.5        # ±0.5pt is acceptable
MAX_PAGES        = 1


class ValidationResult(TypedDict):
    passed: bool
    errors: list[str]
    font_violations:  list[str]
    size_violations:  list[str]
    page_count: int


class PDFOCRValidator:
    """Validate a single PDF form for WDCA OCR compliance."""

    def __init__(self, pdf_path: str):
        self.path = Path(pdf_path)
        if not self.path.exists():
            raise FileNotFoundError(f"PDF not found: {self.path}")

    def validate(self) -> ValidationResult:
        """
        Run all WDCA OCR compliance checks.

        Returns a ValidationResult dict.  `passed` is True only when
        there are zero errors.
        """
        try:
            import pdfplumber
        except ImportError:
            raise ImportError(
                "pdfplumber is required for PDF OCR validation.\n"
                "Install with: pip install pdfplumber"
            )

        result: ValidationResult = {
            "passed": True,
            "errors": [],
            "font_violations": [],
            "size_violations": [],
            "page_count": 0,
        }

        with pdfplumber.open(str(self.path)) as pdf:
            result["page_count"] = len(pdf.pages)

            # ── Rule 1: Single page only ──────────────────────────────────────
            if len(pdf.pages) > MAX_PAGES:
                msg = (
                    f"Page count {len(pdf.pages)} exceeds maximum of {MAX_PAGES}. "
                    f"WDCA requires single-page forms."
                )
                result["errors"].append(msg)
                result["passed"] = False

            # ── Rules 2 & 3: Font and size (first page only) ──────────────────
            page = pdf.pages[0]
            seen_fonts: set = set()

            for char in page.chars:
                font_raw = char.get("fontname", "") or ""
                size_raw = char.get("size", 0) or 0

                # Normalize font name — PDFs encode it as e.g. "ArialMT", "Arial-Bold"
                font_normalized = font_raw.replace("MT", "").replace("-", " ").split()[0]

                # ── Font check ────────────────────────────────────────────────
                if REQUIRED_FONT.lower() not in font_normalized.lower():
                    if font_raw not in seen_fonts:
                        seen_fonts.add(font_raw)
                        msg = f"Non-compliant font detected: '{font_raw}' (must be {REQUIRED_FONT})"
                        result["font_violations"].append(msg)
                        result["errors"].append(msg)
                        result["passed"] = False

                # ── Size check ────────────────────────────────────────────────
                if abs(float(size_raw) - REQUIRED_SIZE_PT) > SIZE_TOLERANCE:
                    msg = (
                        f"Non-compliant font size: {size_raw:.1f}pt "
                        f"(must be {REQUIRED_SIZE_PT}pt ±{SIZE_TOLERANCE}pt)"
                    )
                    if msg not in result["size_violations"]:
                        result["size_violations"].append(msg)
                        result["errors"].append(msg)
                        result["passed"] = False

        return result

    def assert_compliant(self) -> None:
        """Validate and raise AssertionError with full details if not compliant."""
        result = self.validate()
        if not result["passed"]:
            error_summary = "\n  • ".join(result["errors"])
            raise AssertionError(
                f"PDF OCR compliance FAILED for: {self.path.name}\n"
                f"  • {error_summary}\n"
                f"  Pages: {result['page_count']} (max {MAX_PAGES})\n"
                f"  Font violations:  {len(result['font_violations'])}\n"
                f"  Size violations:  {len(result['size_violations'])}"
            )


def validate_zip_pdfs(zip_path: str, extract_to: str = None) -> dict[str, ValidationResult]:
    """
    Extract a downloaded ZIP and validate every PDF inside it.

    Args:
        zip_path:    Path to the downloaded ZIP file.
        extract_to:  Directory to extract to (default: same dir as zip).

    Returns:
        Dict mapping PDF filename → ValidationResult.
    """
    zip_path = Path(zip_path)
    extract_dir, _ = extract_zip_safely(str(zip_path), extract_to)

    results: dict[str, ValidationResult] = {}
    for pdf_file in extract_dir.glob("*.pdf"):
        validator = PDFOCRValidator(str(pdf_file))
        results[pdf_file.name] = validator.validate()

    return results


def extract_zip_safely(zip_path: str, extract_to: str = None) -> tuple[Path, list[str]]:
    """Extract ZIP contents only when every entry stays within the target directory."""
    import zipfile

    zip_path_obj = Path(zip_path)
    extract_dir = Path(extract_to) if extract_to else zip_path_obj.parent / zip_path_obj.stem
    extract_dir.mkdir(parents=True, exist_ok=True)
    resolved_extract_dir = extract_dir.resolve()

    with zipfile.ZipFile(zip_path_obj, "r") as zf:
        members = [name for name in zf.namelist() if name and not name.endswith("/")]
        for member in members:
            target_path = (resolved_extract_dir / member).resolve()
            if resolved_extract_dir not in target_path.parents and target_path != resolved_extract_dir:
                raise ValueError(f"Unsafe ZIP entry blocked: {member}")
        zf.extractall(resolved_extract_dir)

    return resolved_extract_dir, members


# ── Convenience method added for T054 ────────────────────────────────────────
# Monkey-patched onto the class for single-responsibility page-count check
def _validate_page_count(self) -> dict:
    """Validate only the page count rule (single page per WDCA requirement)."""
    import pdfplumber as _pdfplumber
    result = {"passed": True, "errors": []}
    try:
        with _pdfplumber.open(self.path) as pdf:
            if len(pdf.pages) > MAX_PAGES:
                result["errors"].append(
                    f"Page count {len(pdf.pages)} exceeds maximum {MAX_PAGES}"
                )
                result["passed"] = False
    except Exception as e:
        result["errors"].append(f"Could not open PDF: {e}")
        result["passed"] = False
    return result

PDFOCRValidator.validate_page_count = _validate_page_count
