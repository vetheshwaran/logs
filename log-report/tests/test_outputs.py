import json
from pathlib import Path


def _load_report():
    path = Path("/app/report.json")
    assert path.exists(), "no report.json found"
    assert path.stat().st_size > 0, "report.json is empty"
    return json.loads(path.read_text())


def test_report_valid_json():
    """The report file is valid JSON with the expected keys."""
    report = _load_report()
    for key in ("total_requests", "unique_ips", "top_path"):
        assert key in report, f"report.json missing key: {key}"


def test_total_requests():
    report = _load_report()
    assert report["total_requests"] == 6, (
        f"expected total_requests=6, got {report['total_requests']}"
    )


def test_unique_ips():
    report = _load_report()
    assert report["unique_ips"] == 3, (
        f"expected unique_ips=3, got {report['unique_ips']}"
    )


def test_top_path():
    report = _load_report()
    assert report["top_path"] == "/index.html", (
        f"expected top_path=/index.html, got {report['top_path']}"
    )
