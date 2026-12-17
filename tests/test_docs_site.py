"""Automated integrity and asset checks for the NeuralForge AI GitHub Pages marketing site."""

import os
import re


DOCS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "docs"))
INDEX_HTML = os.path.join(DOCS_DIR, "index.html")


def test_docs_cname_and_index_exist():
    """Verify docs/index.html and docs/CNAME exist with the official neuralforge.wisrovi.dev domain."""
    assert os.path.isfile(INDEX_HTML), "docs/index.html must exist"
    cname_path = os.path.join(DOCS_DIR, "CNAME")
    assert os.path.isfile(cname_path), "docs/CNAME must exist"
    with open(cname_path, "r", encoding="utf-8") as fh:
        assert "neuralforge.wisrovi.dev" in fh.read().strip()


def test_docs_local_media_assets_and_pdf_valid():
    """Verify every ./media/... asset referenced in docs/index.html exists and sample_report.pdf is valid."""
    with open(INDEX_HTML, "r", encoding="utf-8") as fh:
        html = fh.read()
    refs = set(re.findall(r'["\']\./(media/[^"\']+)["\']', html))
    assert len(refs) >= 3, f"Expected at least 3 local media references, found {refs}"
    for rel in refs:
        full = os.path.join(DOCS_DIR, rel)
        assert os.path.isfile(full), f"Missing referenced media asset: {rel}"
        assert os.path.getsize(full) > 0, f"Empty referenced media asset: {rel}"
        if rel.endswith(".pdf"):
            assert os.path.getsize(full) > 100_000, f"PDF {rel} unexpectedly small"
            with open(full, "rb") as pdf_fh:
                assert pdf_fh.read(4) == b"%PDF", f"{rel} does not have valid %PDF header"


def test_docs_interactive_controls_and_zero_placeholders():
    """Verify required interactive DOM IDs, JS handlers, and absence of template placeholders."""
    with open(INDEX_HTML, "r", encoding="utf-8") as fh:
        html = fh.read()
    for required_id in ("roi-currency", "roi-money", "roi-runs", "inst-docker", "inst-k8s", "inst-mcp"):
        assert f'id="{required_id}"' in html, f"Missing interactive element #{required_id}"
    for required_fn in ("function updateRoi()", "function copyCode(", "function switchTab("):
        assert required_fn in html, f"Missing JS handler {required_fn}"
    lowered = html.lower()
    for forbidden in ("lorem ipsum", "todo:", "<your_password>"):
        assert forbidden not in lowered, f"Forbidden placeholder found in docs/index.html: {forbidden}"
