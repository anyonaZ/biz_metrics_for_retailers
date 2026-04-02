# src/reporting/html_renderer.py


from __future__ import annotations

from pathlib import Path
from jinja2 import Environment, FileSystemLoader, select_autoescape

from config.report_config import REPORT_TEMPLATES_DIR, REPORT_CSS_PATH


def build_jinja_environment(template_dir: Path = REPORT_TEMPLATES_DIR) -> Environment:
    """
    Build a Jinja environment for HTML report rendering.
    """
    return Environment(
        loader=FileSystemLoader(str(template_dir)),
        autoescape=select_autoescape(["html", "xml"]),
        trim_blocks=True,
        lstrip_blocks=True,
    )


def render_report_html(
    pdf_ready_payload: dict,
    template_name: str = "base.html",
) -> str:
    """
    Render the full HTML report from the PDF-ready payload.
    """
    env = build_jinja_environment()
    template = env.get_template(template_name)

    html = template.render(
        payload=pdf_ready_payload,
        css_path=REPORT_CSS_PATH,
    )
    return html


def save_rendered_html(
    html: str,
    output_path: Path,
) -> Path:
    """
    Save rendered HTML to disk.
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(html, encoding="utf-8")
    return output_path