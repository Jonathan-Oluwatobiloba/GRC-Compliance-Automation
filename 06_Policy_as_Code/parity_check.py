"""Compare the Rego policies with the Python auditor on identical inputs.

Inputs: the project's two CSV manifests (captured exactly as the auditor parses
them), the vendor profiles, and an exhaustive grid of edge cases.
Exit code 1 means an unexplained difference was found.
Needs the OPA CLI on PATH, or set the OPA environment variable to its location.
"""
import csv
import io
import itertools
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "02_Compliance_Auditor"))
import compliance_auditor as auditor  # noqa: E402

GROUPS = {
    "encryption": "check_data_encryption",
    "cross_border": "check_cross_border_transfer",
    "nigerian_transfer": "check_nigerian_pii_spd_transfer",
}


def find_opa():
    return os.environ.get("OPA") or shutil.which("opa")


def python_data(record, approved=()):
    with patch.object(auditor, "APPROVED_ADEQUACY_JURISDICTIONS", list(approved)):
        return {g: sorted(getattr(auditor, fn)(record)) for g, fn in GROUPS.items()}


def python_backup(record):
    return {"backup": sorted(auditor.check_backup_compliance(record))}


def capture(function_name, runner):
    """Run an auditor entry point and record the dicts it passes to a check."""
    seen, original = [], getattr(auditor, function_name)

    def spy(system):
        seen.append(dict(system))
        return original(system)

    with tempfile.TemporaryDirectory() as tmp, \
            patch.object(auditor, "EVIDENCE_DIR", Path(tmp)), \
            patch.object(auditor, function_name, spy), \
            redirect_stdout(io.StringIO()):
        runner()
    if not seen:
        raise RuntimeError(f"No records captured from {function_name}")
    return seen


def project_records():
    backup = capture("check_backup_compliance", auditor.audit_backup_manifest)
    data = capture("check_data_encryption", auditor.audit_data_protection)
    for path in sorted((ROOT / "01_TPRM_Engine" / "vendor_profiles").glob("*.json")):
        data.append(json.loads(path.read_text(encoding="utf-8-sig")))
    return backup, data


def grid(**axes):
    for values in itertools.product(*axes.values()):
        yield {k: v for k, v in zip(axes, values) if v is not None}


def edge_data():
    yield from grid(
        handles_sensitive_data=[True, False, None, "true"],
        encryption_at_rest=[True, False, None],
        encryption_in_transit=[True, False, None],
        cross_border_transfer=[True, False, None],
        transfer_safeguards_documented=[True, False],
        transfer_approved=[True, False],
        data_origin_country=["Nigeria", " nigeria ", "Ghana", "", None],
        processing_country=["Nigeria", "United States", " ", None],
        data_categories=[["PII"], ["spd "], ["NONE"], [], ["PII", 5], "PII", None],
    )


def edge_backup():
    yield from grid(
        asset_name=["Customer Database", "Public Website", "Core Business Applications",
                    "Unknown", None],
        backup_copies=[None, 0, 2, 3, 5, -1, 2.5, True, "3"],
        storage_types=[None, 1, 2, True, 1.5],
        offline_or_immutable_backup=[True, False, None, "true"],
        actual_rpo_minutes=[None, 0, 14.5, 15, 16, 60, 240, -1, True, "abc"],
    )


# Inputs where the engines are expected to disagree. Reported, never hidden.
KNOWN_DIFFERENCES = [
    ("backup", "Whole-number float 3.0 as a copy count",
     {"asset_name": "Customer Database", "backup_copies": 3.0, "storage_types": 2,
      "offline_or_immutable_backup": True, "actual_rpo_minutes": 15},
     "Python rejects a float by type; JSON/Rego numbers have no int/float type. "
     "The CSV path converts counts to int first, so the manifest is unaffected."),
    ("data", "Origin country prefixed by control character U+001F",
     {"handles_sensitive_data": True, "encryption_at_rest": True,
      "encryption_in_transit": False, "cross_border_transfer": False,
      "data_origin_country": "\x1fNigeria", "processing_country": "United States",
      "data_categories": ["PII"]},
     "Python str.strip() removes U+001F; OPA trim_space does not, so Rego does not "
     "recognise the origin as Nigeria. Validate or clean text before evaluation."),
]


def opa_eval(opa, kind, records, approved=()):
    with tempfile.TemporaryDirectory() as tmp:
        source = Path(tmp) / "input.json"
        source.write_text(json.dumps({"cases": records}, allow_nan=False), encoding="utf-8")
        config = Path(tmp) / "config.json"
        config.write_text(json.dumps(
            {"config": {"approved_adequacy_jurisdictions": list(approved)}}), encoding="utf-8")
        package = "backup" if kind == "backup" else "data_protection"
        query = f"[r | some c in input.cases; r := data.grc.{package}.findings with input as c]"
        command = [opa, "eval", "--format", "json", "--data", str(HERE / "policy"),
                   "--data", str(config), "--input", str(source), query]
        done = subprocess.run(command, capture_output=True, text=True)
        if done.returncode != 0:
            raise RuntimeError(done.stdout + done.stderr)
        results = json.loads(done.stdout)["result"][0]["expressions"][0]["value"]
    if len(results) != len(records):
        raise RuntimeError(f"OPA returned {len(results)} results for {len(records)} inputs")
    if kind == "backup":
        return [{"backup": sorted(r)} for r in results]
    return [{g: sorted(r[g]) for g in GROUPS} for r in results]


def normalise(result):
    """Treat '15.0 minutes' and '15 minutes' as the same number."""
    return {g: sorted(re.sub(r"(\d+)\.0 minutes", r"\1 minutes", m) for m in messages)
            for g, messages in result.items()}


def compare(opa, kind, records, approved=()):
    rego = opa_eval(opa, kind, records, approved)
    tally = {"cases": len(records), "exact": 0, "format_only": 0, "different": []}
    for record, from_rego in zip(records, rego):
        from_python = (python_backup(record) if kind == "backup"
                       else python_data(record, approved))
        if from_python == from_rego:
            tally["exact"] += 1
        elif normalise(from_python) == normalise(from_rego):
            tally["format_only"] += 1
        else:
            tally["different"].append(
                {"input": record, "python": from_python, "rego": from_rego})
    return tally


def run(opa):
    backup, data = project_records()
    approved = ["United States"]
    suites = {
        "Project backup manifest": compare(opa, "backup", backup),
        "Project data protection CSV + vendor profiles": compare(opa, "data", data),
        "Edge grid: backup": compare(opa, "backup", list(edge_backup())),
        "Edge grid: data protection (no approved list)":
            compare(opa, "data", list(edge_data())),
        "Edge grid: data protection (US approved)":
            compare(opa, "data", list(edge_data()), approved),
    }
    known = []
    for kind, title, record, why in KNOWN_DIFFERENCES:
        result = compare(opa, kind, [record])
        known.append({"title": title, "why": why, "observed": result["different"]})
    return suites, known


def main():
    opa = find_opa()
    if not opa:
        print("ERROR: OPA CLI not found. Install it or set the OPA environment variable.")
        return 2
    suites, known = run(opa)
    print(f"{'Suite':<48}{'Cases':>7}{'Exact':>7}{'Format':>8}{'Differ':>8}")
    for name, t in suites.items():
        print(f"{name:<48}{t['cases']:>7}{t['exact']:>7}{t['format_only']:>8}"
              f"{len(t['different']):>8}")
    print("\nFormat = same finding; only '15.0 minutes' (Python) vs '15 minutes' (Rego).")
    print("\nKnown differences, probed separately:")
    for item in known:
        print(f"\n* {item['title']}\n  {item['why']}")
        for diff in item["observed"]:
            for group in diff["python"]:
                only_py = sorted(set(diff["python"][group]) - set(diff["rego"][group]))
                only_rego = sorted(set(diff["rego"][group]) - set(diff["python"][group]))
                for label, messages in (("python only", only_py), ("rego only  ", only_rego)):
                    for message in messages:
                        print(f"    {label}: {message}")
    unexplained = [d for t in suites.values() for d in t["different"]]
    stale = [k["title"] for k in known if not k["observed"]]
    if unexplained:
        print("\nUNEXPLAINED DIFFERENCES (first 3):")
        print(json.dumps(unexplained[:3], indent=2))
    if stale:
        print("\nKnown differences that no longer occur: " + ", ".join(stale))
    print("\nPARITY " + ("FAILED" if unexplained or stale else "PASSED"))
    return 1 if unexplained or stale else 0


if __name__ == "__main__":
    sys.exit(main())
