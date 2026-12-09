
import csv
import math
import random
import struct
import zlib
from pathlib import Path


# ============================================================
# FAIR-STYLE MONTE CARLO RISK SIMULATION
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent
OUTPUT_DIR = Path(__file__).resolve().parent

VENDOR_FILE = PROJECT_ROOT / "01_TPRM_Engine" / "vendor_risk_register.csv"
BCDR_FILE = (
    PROJECT_ROOT
    / "04_Validation_Evidence"
    / "BCDR_Backup_Audit_20261201_065632.csv"
)

ITERATIONS = 10_000
RANDOM_SEED = 42
CURRENCY = "NGN"

# Each tuple contains:
# (minimum, most likely, maximum)

RISKS = [
    {
        "id": "R01",
        "name": "Sensitive-data exposure",
        "source": "DataBridge Demonstration Ltd",
        "evidence": "Missing encryption at rest",
        "tef": (2.0, 4.0, 6.0),
        "vulnerability": (0.25, 0.40, 0.60),
        "loss": (20_000_000, 60_000_000, 150_000_000),
    },
    {
        "id": "R02",
        "name": "Cross-border personal-data exposure",
        "source": "DataBridge Demonstration Ltd",
        "evidence": "Missing transfer safeguards and encryption in transit",
        "tef": (1.0, 2.0, 3.0),
        "vulnerability": (0.20, 0.35, 0.50),
        "loss": (15_000_000, 50_000_000, 120_000_000),
    },
    {
        "id": "R03",
        "name": "Customer Database data-loss exposure",
        "source": "Customer Database",
        "evidence": "Actual RPO 20 minutes exceeds 15-minute target",
        "tef": (0.5, 1.0, 2.0),
        "vulnerability": (0.10, 0.20, 0.30),
        "loss": (5_000_000, 20_000_000, 60_000_000),
    },
    {
        "id": "R04",
        "name": "Security Monitoring recovery exposure",
        "source": "Security Monitoring and Logging",
        "evidence": "No offline or immutable backup documented",
        "tef": (0.2, 0.5, 1.0),
        "vulnerability": (0.20, 0.35, 0.50),
        "loss": (3_000_000, 12_000_000, 40_000_000),
    },
    {
        "id": "R05",
        "name": "Public Website recovery exposure",
        "source": "Public Website",
        "evidence": "Fewer than three backup copies maintained",
        "tef": (0.5, 1.0, 2.0),
        "vulnerability": (0.10, 0.20, 0.35),
        "loss": (2_000_000, 8_000_000, 25_000_000),
    },
]


# ============================================================
# SOURCE EVIDENCE VALIDATION
# ============================================================

def read_csv(path):
    if not path.is_file():
        raise FileNotFoundError(f"Required evidence file missing: {path}")

    with path.open("r", encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def validate_source_evidence():
    vendors = read_csv(VENDOR_FILE)
    bcdr = read_csv(BCDR_FILE)

    databridge = next(
        (
            row for row in vendors
            if row.get("vendor_name", "").strip()
            == "DataBridge Demonstration Ltd"
        ),
        None,
    )

    if databridge is None:
        raise ValueError("DataBridge vendor record was not found.")

    overrides = databridge.get("critical_overrides", "").lower()

    required_vendor_evidence = [
        "not encrypted at rest",
        "transfer safeguards",
        "encryption in transit",
    ]

    for phrase in required_vendor_evidence:
        if phrase not in overrides:
            raise ValueError(
                f"DataBridge evidence validation failed: {phrase}"
            )

    expected_bcdr_findings = {
        "Customer Database": (
            "actual rpo of 20.0 minutes exceeds the 15-minute target"
        ),
        "Security Monitoring and Logging": (
            "no offline or immutable backup is documented"
        ),
        "Public Website": (
            "fewer than 3 backup copies are maintained"
        ),
    }

    for asset, expected_text in expected_bcdr_findings.items():
        matching_rows = [
            row for row in bcdr
            if row.get("asset_name", "").strip() == asset
            and row.get("status", "").strip().upper() == "FAIL"
        ]

        if not matching_rows:
            raise ValueError(
                f"No FAIL evidence found for {asset}."
            )

        combined_findings = " ".join(
            row.get("finding", "").lower()
            for row in matching_rows
        )

        if expected_text not in combined_findings:
            raise ValueError(
                f"BCDR evidence does not match the expected finding: {asset}"
            )

    print("SOURCE EVIDENCE VALIDATION: PASS")
    print("Vendor risk evidence: PASS")
    print("Three selected BCDR findings: PASS")


# ============================================================
# MONTE CARLO SAMPLING FUNCTIONS
# ============================================================

def triangular_sample(rng, parameters):
    minimum, most_likely, maximum = parameters
    return rng.triangular(minimum, maximum, most_likely)


def poisson_sample(rng, rate):
    """Knuth Poisson sampler, suitable for the model's low rates."""
    if rate <= 0:
        return 0

    limit = math.exp(-rate)
    product = 1.0
    count = 0

    while product > limit:
        count += 1
        product *= rng.random()

    return count - 1


def percentile(values, probability):
    """Nearest-rank percentile."""
    ordered = sorted(values)
    rank = max(1, math.ceil(probability * len(ordered)))
    return ordered[rank - 1]


# ============================================================
# SIMULATION
# ============================================================

def simulate_risk(rng, risk):
    annual_losses = []

    for _ in range(ITERATIONS):
        tef = triangular_sample(rng, risk["tef"])
        vulnerability = triangular_sample(
            rng, risk["vulnerability"]
        )

        loss_event_frequency = tef * vulnerability

        event_count = poisson_sample(
            rng, loss_event_frequency
        )

        annual_loss = 0.0

        for _ in range(event_count):
            event_loss = triangular_sample(
                rng, risk["loss"]
            )
            annual_loss += event_loss

        annual_losses.append(annual_loss)

    return annual_losses


def generate_results(rng):
    results = []
    all_losses = {}

    for risk in RISKS:
        annual_losses = simulate_risk(rng, risk)
        all_losses[risk["id"]] = annual_losses

        mean_loss = sum(annual_losses) / ITERATIONS
        percentile_95 = percentile(annual_losses, 0.95)

        results.append({
            "risk_id": risk["id"],
            "risk_name": risk["name"],
            "source": risk["source"],
            "iterations": ITERATIONS,
            "mean_annual_loss_ngn": round(mean_loss, 2),
            "95th_percentile_annual_loss_ngn": round(
                percentile_95, 2
            ),
            "currency": CURRENCY,
        })

    return results, all_losses


# ============================================================
# CSV OUTPUTS
# ============================================================

def write_results_csv(results):
    path = OUTPUT_DIR / "risk_simulation_results.csv"

    fieldnames = list(results[0].keys())

    with path.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(results)

    return path


def write_exceedance_csv(all_losses):
    path = OUTPUT_DIR / "loss_exceedance.csv"

    fieldnames = [
        "risk_id",
        "risk_name",
        "annual_loss_threshold_ngn",
        "exceedance_probability",
        "exceedance_frequency_per_year",
    ]

    with path.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()

        for risk in RISKS:
            losses = sorted(
                all_losses[risk["id"]],
                reverse=True
            )

            for index, loss in enumerate(losses):
                probability = (index + 1) / ITERATIONS

                writer.writerow({
                    "risk_id": risk["id"],
                    "risk_name": risk["name"],
                    "annual_loss_threshold_ngn": round(loss, 2),
                    "exceedance_probability": round(
                        probability, 6
                    ),
                    "exceedance_frequency_per_year": round(
                        probability, 6
                    ),
                })

    return path


# ============================================================
# PNG CHART GENERATION - PYTHON STANDARD LIBRARY ONLY
# ============================================================


def create_png(path, all_losses):
    width = 1200
    height = 800
    pixels = bytearray([255] * (width * height * 3))

    margin_left = 125
    margin_right = 60
    margin_top = 115
    margin_bottom = 160

    plot_width = width - margin_left - margin_right
    plot_height = height - margin_top - margin_bottom

    max_loss = max(
        max(values) for values in all_losses.values()
    )
    max_loss = max(max_loss, 1)

    colors = [
        (35, 95, 180),
        (220, 80, 55),
        (40, 145, 95),
        (145, 85, 175),
        (220, 155, 35),
    ]

    black = (30, 30, 30)
    grid_color = (220, 220, 220)

    # Compact 3x5 bitmap font.
    glyphs = {
        "A": ["010", "101", "111", "101", "101"],
        "B": ["110", "101", "110", "101", "110"],
        "C": ["011", "100", "100", "100", "011"],
        "D": ["110", "101", "101", "101", "110"],
        "E": ["111", "100", "110", "100", "111"],
        "F": ["111", "100", "110", "100", "100"],
        "G": ["011", "100", "101", "101", "011"],
        "H": ["101", "101", "111", "101", "101"],
        "I": ["111", "010", "010", "010", "111"],
        "J": ["001", "001", "001", "101", "010"],
        "K": ["101", "101", "110", "101", "101"],
        "L": ["100", "100", "100", "100", "111"],
        "M": ["101", "111", "111", "101", "101"],
        "N": ["101", "111", "111", "111", "101"],
        "O": ["010", "101", "101", "101", "010"],
        "P": ["110", "101", "110", "100", "100"],
        "Q": ["010", "101", "101", "111", "011"],
        "R": ["110", "101", "110", "101", "101"],
        "S": ["011", "100", "010", "001", "110"],
        "T": ["111", "010", "010", "010", "010"],
        "U": ["101", "101", "101", "101", "111"],
        "V": ["101", "101", "101", "101", "010"],
        "W": ["101", "101", "111", "111", "101"],
        "X": ["101", "101", "010", "101", "101"],
        "Y": ["101", "101", "010", "010", "010"],
        "Z": ["111", "001", "010", "100", "111"],
        "0": ["111", "101", "101", "101", "111"],
        "1": ["010", "110", "010", "010", "111"],
        "2": ["110", "001", "010", "100", "111"],
        "3": ["110", "001", "010", "001", "110"],
        "4": ["101", "101", "111", "001", "001"],
        "5": ["111", "100", "110", "001", "110"],
        "6": ["011", "100", "110", "101", "010"],
        "7": ["111", "001", "010", "010", "010"],
        "8": ["010", "101", "010", "101", "010"],
        "9": ["010", "101", "011", "001", "110"],
        "-": ["000", "000", "111", "000", "000"],
        "(": ["001", "010", "010", "010", "001"],
        ")": ["100", "010", "010", "010", "100"],
        "%": ["101", "001", "010", "100", "101"],
        ".": ["000", "000", "000", "000", "010"],
        " ": ["000", "000", "000", "000", "000"],
    }

    def set_pixel(x, y, color):
        if 0 <= x < width and 0 <= y < height:
            offset = (y * width + x) * 3
            pixels[offset:offset + 3] = bytes(color)

    def draw_line(x1, y1, x2, y2, color):
        dx = abs(x2 - x1)
        dy = abs(y2 - y1)
        steps = max(dx, dy, 1)

        for step_index in range(steps + 1):
            x = round(
                x1 + (x2 - x1) * step_index / steps
            )
            y = round(
                y1 + (y2 - y1) * step_index / steps
            )
            set_pixel(x, y, color)

    def draw_text(text, x, y, color=black, scale=2,
                  align="left"):
        text = text.upper()
        character_width = 4 * scale
        total_width = len(text) * character_width - scale

        if align == "center":
            x -= total_width // 2
        elif align == "right":
            x -= total_width

        for character in text:
            pattern = glyphs.get(character)

            if pattern:
                for row_index, row in enumerate(pattern):
                    for col_index, bit in enumerate(row):
                        if bit == "1":
                            for sy in range(scale):
                                for sx in range(scale):
                                    set_pixel(
                                        x + col_index * scale + sx,
                                        y + row_index * scale + sy,
                                        color
                                    )

            x += character_width

    # Chart title and vertical-axis description.
    draw_text(
        "LOSS EXCEEDANCE CHART - FIVE GRC RISKS",
        width // 2, 25, scale=3, align="center"
    )

    draw_text(
        "ANNUAL LOSS (NGN MILLIONS)",
        margin_left, 75, scale=2
    )

    # Grid lines and numerical vertical-axis labels.
    for index in range(6):
        fraction = index / 5
        y = margin_top + round(plot_height * fraction)

        draw_line(
            margin_left, y,
            margin_left + plot_width, y,
            grid_color
        )

        loss_millions = round(
            (max_loss / 1_000_000) * (1 - fraction)
        )

        draw_text(
            str(loss_millions),
            margin_left - 12,
            y - 5,
            scale=2,
            align="right"
        )

    # Horizontal-axis grid lines and probability labels.
    for index in range(6):
        fraction = index / 5
        x = margin_left + round(plot_width * fraction)

        draw_line(
            x, margin_top,
            x, margin_top + plot_height,
            grid_color
        )

        draw_text(
            f"{index * 20}%",
            x,
            margin_top + plot_height + 15,
            scale=2,
            align="center"
        )

    # Plot border.
    draw_line(
        margin_left, margin_top,
        margin_left + plot_width, margin_top,
        black
    )
    draw_line(
        margin_left, margin_top + plot_height,
        margin_left + plot_width, margin_top + plot_height,
        black
    )
    draw_line(
        margin_left, margin_top,
        margin_left, margin_top + plot_height,
        black
    )
    draw_line(
        margin_left + plot_width, margin_top,
        margin_left + plot_width,
        margin_top + plot_height,
        black
    )

    # Plot the five empirical loss-exceedance curves.
    for risk_index, risk in enumerate(RISKS):
        values = sorted(
            all_losses[risk["id"]],
            reverse=True
        )

        color = colors[risk_index]
        previous_point = None

        step = max(1, len(values) // 1000)

        for index in range(0, len(values), step):
            loss = values[index]
            probability = (index + 1) / ITERATIONS

            x = margin_left + round(
                probability * plot_width
            )

            y = margin_top + round(
                (1 - loss / max_loss) * plot_height
            )

            point = (x, y)

            if previous_point is not None:
                draw_line(
                    previous_point[0],
                    previous_point[1],
                    point[0],
                    point[1],
                    color
                )

            previous_point = point

    # Horizontal-axis description.
    draw_text(
        "EXCEEDANCE PROBABILITY (%)",
        width // 2,
        height - 90,
        scale=2,
        align="center"
    )

    # Legend for all five risk scenarios.
    legend_y = height - 35

    for index, risk in enumerate(RISKS):
        start_x = margin_left + index * 205

        draw_line(
            start_x,
            legend_y,
            start_x + 30,
            legend_y,
            colors[index]
        )

        draw_text(
            risk["id"],
            start_x + 40,
            legend_y - 5,
            scale=2
        )

    # Encode PNG scanlines.
    raw = bytearray()

    for y in range(height):
        raw.append(0)
        start = y * width * 3
        raw.extend(pixels[start:start + width * 3])

    def chunk(chunk_type, data):
        return (
            struct.pack(">I", len(data))
            + chunk_type
            + data
            + struct.pack(
                ">I",
                zlib.crc32(chunk_type + data) & 0xffffffff
            )
        )

    png = bytearray(b"\x89PNG\r\n\x1a\n")

    png.extend(chunk(
        b"IHDR",
        struct.pack(">2I5B", width, height, 8, 2, 0, 0, 0)
    ))

    metadata = (
        b"Title\x00Loss Exceedance Chart - Five GRC Risks"
    )
    png.extend(chunk(b"tEXt", metadata))

    png.extend(chunk(b"IDAT", zlib.compress(bytes(raw), 9)))
    png.extend(chunk(b"IEND", b""))

    path.write_bytes(png)
    return path


# ============================================================
# MAIN EXECUTION
# ============================================================

def main():
    print("=" * 60)
    print("FAIR-STYLE MONTE CARLO RISK SIMULATION")
    print("=" * 60)

    validate_source_evidence()

    rng = random.Random(RANDOM_SEED)

    results, all_losses = generate_results(rng)

    results_path = write_results_csv(results)
    exceedance_path = write_exceedance_csv(all_losses)
    chart_path = create_png(
        OUTPUT_DIR / "loss_exceedance.png",
        all_losses
    )

    print("\nSIMULATION CONFIGURATION")
    print(f"Iterations: {ITERATIONS:,}")
    print(f"Random seed: {RANDOM_SEED}")
    print(f"Risk scenarios: {len(RISKS)}")
    print(f"Currency: {CURRENCY}")

    print("\nRISK RESULTS")

    for result in results:
        print(
            f"{result['risk_id']} - {result['risk_name']}"
        )
        print(
            "  Mean annual loss: "
            f"NGN {result['mean_annual_loss_ngn']:,.2f}"
        )
        print(
            "  95th percentile: "
            "NGN "
            f"{result['95th_percentile_annual_loss_ngn']:,.2f}"
        )

    print("\nGENERATED FILES")

    for output in (
        results_path,
        exceedance_path,
        chart_path,
    ):
        print(f"PASS: {output.name}")

    print("\nSIMULATION EXECUTION: PASS")


if __name__ == "__main__":
    main()
