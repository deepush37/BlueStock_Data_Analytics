
from pathlib import Path
from datetime import datetime
import json
import shutil
import uuid
import copy

ROOT = Path(__file__).resolve().parent
REPORT = ROOT / "bluestock_mf_dashboard.Report"
PAGES = REPORT / "definition" / "pages"

PAGE_ID = "88de37a004f24c778577"
PAGE = PAGES / PAGE_ID
VISUALS = PAGE / "visuals"

PAGE1_VISUALS = PAGES / "edf3c9d21c2e3c55caa8" / "visuals"

if not (PAGE / "page.json").exists():
    raise FileNotFoundError("Page 4 not found.")

# Find valid existing templates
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

VISUALS.mkdir(exist_ok=True)

if list(VISUALS.glob("*/visual.json")):
    raise RuntimeError("Page 4 already contains visuals. Stopping safely.")

# Backup report
backup = ROOT / (
    "Backup_Build_Page4_" + datetime.now().strftime("%Y%m%d_%H%M%S")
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

def create_visual(template_type, visual_type, title,
                  x, y, width, height, roles):
    obj = copy.deepcopy(templates[template_type])
    visual_id = uuid.uuid4().hex[:20]

    obj["name"] = visual_id
    obj["position"] = {
        "x": x, "y": y, "z": 1000,
        "height": height, "width": width,
        "tabOrder": 1000
    }

    obj["visual"]["visualType"] = visual_type
    obj["visual"]["query"] = {"queryState": roles}
    obj.pop("filterConfig", None)

    folder = VISUALS / visual_id
    folder.mkdir(parents=True)

    (folder / "visual.json").write_text(
        json.dumps(obj, indent=2) + "\n",
        encoding="utf-8"
    )
    print("Created:", title, "|", visual_type)

def create_slicer(title, table, column, x, y):
    field = column_field(table, column)

    roles = {
        "Values": {
            "projections": [
                projection(
                    field,
                    f"{table}.{column}",
                    column,
                    True
                )
            ]
        }
    }

    create_visual(
        "slicer", "slicer", title,
        x, y, 260, 190, roles
    )

# Page title
title_obj = copy.deepcopy(templates["textbox"])
title_id = uuid.uuid4().hex[:20]

title_obj["name"] = title_id
title_obj["position"] = {
    "x": 40, "y": 20, "z": 5000,
    "height": 70, "width": 1840,
    "tabOrder": 5000
}

title_obj["visual"]["objects"]["general"][0]["properties"]["paragraphs"][0]["textRuns"][0]["value"] = (
    "BLUESTOCK | SIP & MARKET TRENDS"
)

folder = VISUALS / title_id
folder.mkdir(parents=True)
(folder / "visual.json").write_text(
    json.dumps(title_obj, indent=2) + "\n",
    encoding="utf-8"
)
print("Created: Page title | textbox")

# 1. Monthly SIP inflow trend
sip_roles = {
    "Category": {
        "projections": [
            projection(
                column_field("monthly_sip_inflows", "month"),
                "monthly_sip_inflows.month",
                "month", True
            )
        ]
    },
    "Y": {
        "projections": [
            projection(
                aggregation_field(
                    "monthly_sip_inflows",
                    "sip_inflow_crore", 0
                ),
                "Sum(monthly_sip_inflows.sip_inflow_crore)",
                "Sum of sip_inflow_crore"
            )
        ]
    }
}

create_visual(
    "lineChart", "lineChart",
    "Monthly SIP Inflow Trend",
    330, 120, 750, 400, sip_roles
)

# 2. Nifty 50 trend
nifty_roles = {
    "Category": {
        "projections": [
            projection(
                column_field("benchmark_indices", "date"),
                "benchmark_indices.date",
                "date", True
            )
        ]
    },
    "Y": {
        "projections": [
            projection(
                aggregation_field(
                    "benchmark_indices", "close_value", 0
                ),
                "Sum(benchmark_indices.close_value)",
                "Sum of close_value"
            )
        ]
    }
}

create_visual(
    "lineChart", "lineChart",
    "Nifty 50 Index Trend",
    1110, 120, 770, 400, nifty_roles
)

# 3. Category inflow trend (category and month)
category_roles = {
    "Category": {
        "projections": [
            projection(
                column_field("category_inflows", "month"),
                "category_inflows.month",
                "month", True
            ),
            projection(
                column_field("category_inflows", "category"),
                "category_inflows.category",
                "category"
            )
        ]
    },
    "Y": {
        "projections": [
            projection(
                aggregation_field(
                    "category_inflows", "net_inflow_crore", 0
                ),
                "Sum(category_inflows.net_inflow_crore)",
                "Sum of net_inflow_crore"
            )
        ]
    }
}

create_visual(
    "clusteredBarChart", "clusteredBarChart",
    "Category Net Inflow by Month",
    330, 560, 750, 420, category_roles
)

# 4. Category inflow ranking
top_roles = {
    "Category": {
        "projections": [
            projection(
                column_field("category_inflows", "category"),
                "category_inflows.category",
                "category", True
            )
        ]
    },
    "Y": {
        "projections": [
            projection(
                aggregation_field(
                    "category_inflows", "net_inflow_crore", 0
                ),
                "Sum(category_inflows.net_inflow_crore)",
                "Sum of net_inflow_crore"
            )
        ]
    }
}

create_visual(
    "clusteredBarChart", "clusteredBarChart",
    "Category Net Inflow Ranking",
    1110, 560, 770, 420, top_roles
)

# Slicers
create_slicer(
    "Category Filter",
    "category_inflows", "category", 40, 250
)

create_slicer(
    "Month Filter",
    "category_inflows", "month", 40, 480
)

print("\nPage 4 visual JSON files created.")
print("Total visuals:", len(list(VISUALS.glob("*/visual.json"))))
print("Pages 1, 2 and 3 were not modified.")
print("Open Power BI Desktop to validate.")
