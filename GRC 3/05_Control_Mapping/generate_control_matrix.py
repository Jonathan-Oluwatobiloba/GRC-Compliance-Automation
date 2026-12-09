import csv
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
MAPPING_FILE = BASE_DIR / "controls_map.yaml"

CSV_FILE = BASE_DIR / "control_traceability_matrix.csv"
MD_FILE = BASE_DIR / "control_traceability_matrix.md"
GAP_FILE = BASE_DIR / "control_gap_report.md"

def load_mapping():
    with MAPPING_FILE.open("r", encoding="utf-8-sig") as file:
        data = json.load(file)

    if not isinstance(data.get("controls"), list):
        raise ValueError("Mapping must contain a controls list.")

    return data

def flatten(values):
    return "; ".join(str(value) for value in values)

def generate_csv(controls):
    fields = [
        "id",
        "domain",
        "control",
        "source_files",
        "automated_checks",
        "automation_status",
        "iso_annex_a",
        "ndpa_sections",
        "nist_ai_rmf_functions",
        "nist_applicability",
        "coverage_note",
    ]

    with CSV_FILE.open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()

        for item in controls:
            writer.writerow({
                "id": item.get("id", ""),
                "domain": item.get("domain", ""),
                "control": item.get("control", ""),
                "source_files": flatten(item.get("source_files", [])),
                "automated_checks": flatten(item.get("automated_checks", [])),
                "automation_status": item.get("automation_status", ""),
                "iso_annex_a": flatten(item.get("iso_annex_a", [])),
                "ndpa_sections": flatten(item.get("ndpa_sections", [])),
                "nist_ai_rmf_functions": flatten(
                    item.get("nist_ai_rmf_functions", [])
                ),
                "nist_applicability": item.get("nist_applicability", ""),
                "coverage_note": item.get("coverage_note", ""),
            })

def generate_markdown(data):
    controls = data["controls"]

    lines = [
        "# Control Traceability Matrix",
        "",
        f"**Project:** {data.get('project', '')}",
        f"**Mapping version:** {data.get('mapping_version', '')}",
        "",
        "## Scope and interpretation",
        "",
        "This matrix maps identified project controls to relevant framework "
        "references. It is not a certification, compliance opinion, or "
        "complete catalogue of every framework requirement.",
        "",
        "| ID | Domain | Project control | ISO/IEC 27001:2022 | NDPA 2023 | NIST AI RMF | Automation |",
        "|---|---|---|---|---|---|---|",
    ]

    for item in controls:
        lines.append(
            "| " + " | ".join([
                item.get("id", ""),
                item.get("domain", "").replace("|", "/"),
                item.get("control", "").replace("|", "/"),
                flatten(item.get("iso_annex_a", [])),
                flatten(item.get("ndpa_sections", [])),
                flatten(item.get("nist_ai_rmf_functions", [])),
                item.get("automation_status", ""),
            ]) + " |"
        )

    lines.extend(["", "## Mapping notes", ""])

    for note in data.get("mapping_notes", []):
        lines.append(f"- {note}")

    lines.extend(["", "## Control coverage details", ""])

    for item in controls:
        lines.extend([
            f"### {item.get('id', '')} — {item.get('control', '')}",
            "",
            f"- **Source files:** {flatten(item.get('source_files', []))}",
            f"- **Automated checks:** {flatten(item.get('automated_checks', [])) or 'None'}",
            f"- **Automation status:** {item.get('automation_status', '')}",
            f"- **Coverage note:** {item.get('coverage_note', '')}",
            "",
        ])

    MD_FILE.write_text("\n".join(lines), encoding="utf-8")

def generate_gap_report(data):
    controls = data["controls"]

    policy_only = [
        item for item in controls
        if item.get("automation_status") == "policy_only"
    ]

    no_checks = [
        item for item in controls
        if not item.get("automated_checks")
    ]

    partial = [
        item for item in controls
        if item.get("automation_status") == "partially_automated"
    ]

    lines = [
        "# Project Control Automation Gap Report",
        "",
        "## Scope limitation",
        "",
        "This report identifies automation gaps within the project controls "
        "listed in controls_map.yaml. It does not claim to identify every "
        "unmapped ISO/IEC 27001 Annex A control, NDPA provision, or NIST AI "
        "RMF outcome. A complete framework-wide gap assessment requires a "
        "separately defined framework control catalogue and applicability "
        "assessment.",
        "",
        f"- **Mapped project controls:** {len(controls)}",
        f"- **Policy-only controls:** {len(policy_only)}",
        f"- **Controls without executable checks:** {len(no_checks)}",
        f"- **Partially automated controls:** {len(partial)}",
        "",
        "## Policy-only controls",
        "",
    ]

    if policy_only:
        for item in policy_only:
            lines.extend([
                f"### {item['id']} — {item['control']}",
                "",
                f"- **Source:** {flatten(item.get('source_files', []))}",
                f"- **Coverage:** {item.get('coverage_note', '')}",
                "",
            ])
    else:
        lines.append("No policy-only controls identified.")
        lines.append("")

    lines.extend([
        "## Controls with no executable checks",
        "",
    ])

    if no_checks:
        for item in no_checks:
            lines.append(
                f"- **{item['id']} — {item['control']}** "
                f"(status: {item.get('automation_status', 'unspecified')})"
            )
    else:
        lines.append("No controls without executable checks identified.")

    lines.extend(["", "## Partially automated controls", ""])

    if partial:
        for item in partial:
            lines.extend([
                f"### {item['id']} — {item['control']}",
                "",
                f"- **Automated checks:** {flatten(item.get('automated_checks', [])) or 'None'}",
                f"- **Remaining limitation:** {item.get('coverage_note', '')}",
                "",
            ])
    else:
        lines.append("No partially automated controls identified.")
        lines.append("")

    lines.extend([
        "## Interpretation",
        "",
        "A policy-only or partially automated status is not, by itself, "
        "proof of non-compliance. It identifies where documented controls "
        "lack full executable validation.",
        "",
    ])

    GAP_FILE.write_text("\n".join(lines), encoding="utf-8")

def main():
    data = load_mapping()
    controls = data["controls"]

    ids = [item.get("id") for item in controls]

    if not all(ids):
        raise ValueError("Every control must have a non-empty ID.")

    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate control IDs detected.")

    generate_csv(controls)
    generate_markdown(data)
    generate_gap_report(data)

    print("CONTROL MAPPING GENERATION: PASS")
    print("Controls processed:", len(controls))
    print("CSV:", CSV_FILE.name)
    print("Markdown matrix:", MD_FILE.name)
    print("Gap report:", GAP_FILE.name)
    print("All three output files generated successfully.")

if __name__ == "__main__":
    main()
