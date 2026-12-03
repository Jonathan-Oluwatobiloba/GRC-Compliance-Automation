import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
for folder in ("02_Compliance_Auditor", "05_Controls_Mapping", "06_Policy_as_Code",
               "07_Quantified_Risk", "08_Evidence_Integrity"):
    sys.path.insert(0, str(ROOT / folder))
