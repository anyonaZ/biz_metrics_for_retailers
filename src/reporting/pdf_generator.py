# src/reporting/pdf_generator.py


from __future__ import annotations

from pathlib import Path
from weasyprint import HTML


def generate_pdf_from_html(
    html_string: str,
    output_pdf_path: Path,
    base_url: str | None = None,
) -> Path:
    """
    Render PDF from an HTML string using WeasyPrint.
    """
    output_pdf_path.parent.mkdir(parents=True, exist_ok=True)

    HTML(string=html_string, base_url=base_url).write_pdf(
        target=str(output_pdf_path)
    )

    return output_pdf_path