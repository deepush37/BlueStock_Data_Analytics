
from pathlib import Path
from datetime import datetime
import json
import shutil
import uuid

ROOT = Path(__file__).resolve().parent
REPORT = ROOT / "bluestock_mf_dashboard.Report"
PAGES = REPORT / "definition" / "pages"

PAGE_ID = "6537e5898e8d4765bb30"
PAGE = PAGES / PAGE_ID
VISUALS = PAGE / "visuals"

TEMPLATE_PAGE = PAGES / "edf3c9d21c2e3c55caa8"
TEMPLATE_VISUALS = TEMPLATE_PAGE / "visuals"

if not (PAGE / "page.json").exists():
    raise FileNotFoundError("Fund Performance page not found.")

if not TEMPLATE_VISUALS.exists():
    raise FileNotFoundError("Page 1 visual templates not found.")

if any(VISUALS.glob("*/visual.json")):
    raise RuntimeError(
        "Page 2 already has visuals. No changes made."
    )

# Find existing templates
templates = {}

for file in TEMPLATE_VISUALS.glob("*/visual.json"):
    data = json.loads(file.read_text(encoding="utf-8-sig"))
    visual_type = data.get("visual", {}).get("visualType")
    templates[visual_type] = data

required = ["textbox", "slicer", "lineChart"]

for item in required:
    if item not in templates:
        raise RuntimeError(f"Missing Page 1 template: {item}")

# Backup the report
backup = ROOT / (
    "Backup_Build_Page2_" +
    datetime.now().strftime("%Y%m%d_%H%M%S")
)
shutil.copytree(REPORT, backup)
print("Backup created:", backup)

VISUALS.mkdir(exist_ok=True)

def column(table, field):
    return {
        "Column": {
            "Expression": {
                "SourceRef": {"Entity": table}
            },
            "Property": field
        }
    }

def projection(table, field, aggregation=None):
    if aggregation is None:
        field_obj = column(table, field)
        query_ref = f"{table}.{field}"
        native_ref = field
    else:
        field_obj = {
            "Aggregation": {
                "Expression": {
                    "Column": {
                        "Expression": {
                            "SourceRef": {"Entity": table}
                        },
                        "Property": field
                    }
                },
                "Function": aggregation
            }
        }
        query_ref = f"{aggregation}({table}.{field})"
        native_ref = f"{field}"

    return {
        "field": field_obj,
        "queryRef": query_ref,
        "nativeQueryRef": native_ref
    }

def add_visual(name, visual_type, query_state, position, template_type):
    visual_id = uuid.uuid4().hex[:20]

    obj = json.loads(json.dumps(templates[template_type]))
    obj["name"] = visual_id
    obj["position"] = {
        "x": position[0],
        "y": position[1],
        "z": position[4],
        "width": position[2],
        "height": position[3],
        "tabOrder": position[4]
    }

    obj["visual"]["visualType"] = visual_type
    obj["visual"]["query"] = {"queryState": query_state}
    obj["visual"]["drillFilterOtherVisuals"] = True

    # Remove filters inherited from the Page 1 template
    obj.pop("filterConfig", None)

    folder = VISUALS / visual_id
    folder.mkdir(parents=True)

    (folder / "visual.json").write_text(
        json.dumps(obj, indent=2) + "\n",
        encoding="utf-8"
    )

    print("Created:", name, "|", visual_type)

# Page heading
add_visual(
    "Page title",
    "textbox",
    {},
    (40, 20, 1840, 70, 5000),
    "textbox"
)

# Scatter: risk versus return
scatter_state = {
    "X": {
        "projections": [
            projection("scheme_performance", "return_3yr_pct")
        ]
    },
    "Y": {
        "projections": [
            projection("scheme_performance", "std_dev_ann_pct")
        ]
    },
    "Size": {
        "projections": [
            projection("scheme_performance", "aum_crore")
        ]
    },
    "Legend": {
        "projections": [
            projection("scheme_performance", "category")
        ]
    },
    "Details": {
        "projections": [
            projection("scheme_performance", "scheme_name")
        ]
    }
}

add_visual(
    "Fund Risk vs Return",
    "scatterChart",
    scatter_state,
    (330, 120, 1000, 440, 3000),
    "lineChart"
)

# Fund scorecard table
scorecard_fields = [
    "scheme_name",
    "fund_house",
    "category",
    "return_1yr_pct",
    "return_3yr_pct",
    "return_5yr_pct",
    "sharpe_ratio",
    "std_dev_ann_pct",
    "aum_crore"
]

table_state = {
    "Values": {
        "projections": [
            projection("scheme_performance", field)
            for field in scorecard_fields
        ]
    }
}

add_visual(
    "Fund Performance Scorecard",
    "tableEx",
    table_state,
    (330, 590, 1540, 430, 4000),
    "lineChart"
)

# NAV trend, using the existing fund_master relationship
nav_state = {
    "Category": {
        "projections": [
            projection("nav_history", "date")
        ]
    },
    "Y": {
        "projections": [
            projection("nav_history", "nav", 1)
        ]
    },
    "Series": {
        "projections": [
            projection("fund_master", "scheme_name")
        ]
    }
}

add_visual(
    "NAV Trend",
    "lineChart",
    nav_state,
    (1360, 120, 520, 440, 3100),
    "lineChart"
)

# Slicers
slicers = [
    ("Fund House", "fund_house", 130),
    ("Category", "category", 280),
    ("Plan", "plan", 430)
]

for label, field, y in slicers:
    state = {
        "Values": {
            "projections": [
                projection("fund_master", field)
            ]
        }
    }

    add_visual(
        label + " Filter",
        "slicer",
        state,
        (40, y, 250, 135, 2000 + y),
        "slicer"
    )

print("\nPage 2 visual JSON files created.")
print("Total visuals:", len(list(VISUALS.glob("*/visual.json"))))
print("Page 1 was not modified.")
print("\nOpen Power BI Desktop to validate the visuals.")
