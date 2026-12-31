
from pathlib import Path
from datetime import datetime
import json
import shutil
import uuid
import copy

ROOT = Path(__file__).resolve().parent
REPORT = ROOT / "bluestock_mf_dashboard.Report"
PAGES = REPORT / "definition" / "pages"

PAGE_ID = "aa5b89e098e6496ba26f"
PAGE = PAGES / PAGE_ID
VISUALS = PAGE / "visuals"
PAGE1_VISUALS = PAGES / "edf3c9d21c2e3c55caa8" / "visuals"

if not (PAGE / "page.json").exists():
    raise FileNotFoundError("Page 3 not found.")

# Find original working templates
templates = {}

for f in PAGE1_VISUALS.glob("*/visual.json"):
    obj = json.loads(f.read_text(encoding="utf-8-sig"))
    vtype = obj.get("visual", {}).get("visualType")
    if vtype in ("clusteredBarChart", "lineChart", "slicer", "textbox"):
        templates.setdefault(vtype, obj)

required = ["clusteredBarChart", "lineChart", "slicer", "textbox"]
missing = [x for x in required if x not in templates]
if missing:
    raise RuntimeError("Missing templates: " + ", ".join(missing))

# Stop rather than overwrite existing visuals
VISUALS.mkdir(exist_ok=True)
if list(VISUALS.glob("*/visual.json")):
    raise RuntimeError("Page 3 already has visuals. No files changed.")

# Backup
backup = ROOT / (
    "Backup_Build_Page3_" + datetime.now().strftime("%Y%m%d_%H%M%S")
)
shutil.copytree(REPORT, backup)
print("Backup created:", backup)

def column_field(table, column):
    return {
        "Column": {
            "Expression": {"SourceRef": {"Entity": table}},
            "Property": column
        }
    }

def aggregation_field(table, column, function):
    return {
        "Aggregation": {
            "Expression": {
                "Column": {
                    "Expression": {"SourceRef": {"Entity": table}},
                    "Property": column
                }
            },
            "Function": function
        }
    }

def projection(field, query_ref, native_ref, active=False):
    p = {
        "field": field,
        "queryRef": query_ref,
        "nativeQueryRef": native_ref
    }
    if active:
        p["active"] = True
    return p

def make_visual(template_type, visual_type, title, x, y, w, h,
                roles, filters=None):
    obj = copy.deepcopy(templates[template_type])
    visual_id = uuid.uuid4().hex[:20]

    obj["name"] = visual_id
    obj["position"] = {
        "x": x, "y": y, "z": 1000,
        "height": h, "width": w, "tabOrder": 1000
    }

    obj["visual"]["visualType"] = visual_type
    obj["visual"]["query"] = {"queryState": roles}

    # Remove old filters from the copied template.
    obj.pop("filterConfig", None)

    if filters:
        obj["filterConfig"] = {"filters": filters}

    path = VISUALS / visual_id
    path.mkdir(parents=True)
    (path / "visual.json").write_text(
        json.dumps(obj, indent=2) + "\n",
        encoding="utf-8"
    )
    print("Created:", title, "|", visual_type)

def categorical_filter(table, column):
    return {
        "name": uuid.uuid4().hex[:20],
        "field": column_field(table, column),
        "type": "Categorical"
    }

def make_slicer(title, column, x, y):
    field = column_field("investor_transactions", column)
    roles = {
        "Values": {
            "projections": [
                projection(
                    field,
                    f"investor_transactions.{column}",
                    column,
                    True
                )
            ]
        }
    }
    make_visual(
        "slicer", "slicer", title,
        x, y, 260, 190,
        roles,
        [categorical_filter("investor_transactions", column)]
    )

# Page title
title_obj = copy.deepcopy(templates["textbox"])
title_id = uuid.uuid4().hex[:20]
title_obj["name"] = title_id
title_obj["position"] = {
    "x": 40, "y": 20, "z": 5000,
    "height": 70, "width": 1840, "tabOrder": 5000
}
title_obj["visual"]["objects"]["general"][0]["properties"]["paragraphs"][0]["textRuns"][0]["value"] = (
    "BLUESTOCK | INVESTOR ANALYTICS"
)
title_path = VISUALS / title_id
title_path.mkdir(parents=True)
(title_path / "visual.json").write_text(
    json.dumps(title_obj, indent=2) + "\n",
    encoding="utf-8"
)
print("Created: Page title | textbox")

# 1. Transaction amount by state
state_roles = {
    "Category": {
        "projections": [
            projection(
                column_field("investor_transactions", "state"),
                "investor_transactions.state", "state", True
            )
        ]
    },
    "Y": {
        "projections": [
            projection(
                aggregation_field("investor_transactions", "amount_inr", 0),
                "Sum(investor_transactions.amount_inr)",
                "Sum of amount_inr"
            )
        ]
    }
}
make_visual(
    "clusteredBarChart", "clusteredBarChart",
    "Transaction Amount by State",
    330, 120, 750, 400, state_roles
)

# 2. Transaction type split
type_roles = {
    "Category": {
        "projections": [
            projection(
                column_field("investor_transactions", "transaction_type"),
                "investor_transactions.transaction_type",
                "transaction_type", True
            )
        ]
    },
    "Y": {
        "projections": [
            projection(
                aggregation_field("investor_transactions", "amount_inr", 0),
                "Sum(investor_transactions.amount_inr)",
                "Sum of amount_inr"
            )
        ]
    }
}
make_visual(
    "clusteredBarChart", "donutChart",
    "SIP vs Lumpsum vs Redemption",
    1110, 120, 770, 400, type_roles
)

# 3. Average transaction amount by age group
age_roles = {
    "Category": {
        "projections": [
            projection(
                column_field("investor_transactions", "age_group"),
                "investor_transactions.age_group",
                "age_group", True
            )
        ]
    },
    "Y": {
        "projections": [
            projection(
                aggregation_field("investor_transactions", "amount_inr", 1),
                "Average(investor_transactions.amount_inr)",
                "Average of amount_inr"
            )
        ]
    }
}
make_visual(
    "clusteredBarChart", "clusteredBarChart",
    "Average Transaction Amount by Age Group",
    330, 560, 750, 420, age_roles
)

# 4. Monthly transaction count
month_roles = {
    "Category": {
        "projections": [
            projection(
                column_field("investor_transactions", "transaction_date"),
                "investor_transactions.transaction_date",
                "transaction_date", True
            )
        ]
    },
    "Y": {
        "projections": [
            projection(
                aggregation_field("investor_transactions", "investor_id", 2),
                "Count(investor_transactions.investor_id)",
                "Count of investor_id"
            )
        ]
    }
}
make_visual(
    "lineChart", "lineChart",
    "Monthly Transaction Count",
    1110, 560, 770, 420, month_roles
)

# Slicers
make_slicer("State Filter", "state", 40, 120)
make_slicer("Age Group Filter", "age_group", 40, 350)
make_slicer("City Tier Filter", "city_tier", 40, 580)

print("\nPage 3 visual JSON files created.")
print("Total visuals:", len(list(VISUALS.glob("*/visual.json"))))
print("Page 1 and Page 2 were not modified.")
print("Open Power BI Desktop to validate.")
