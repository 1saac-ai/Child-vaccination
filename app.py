from pathlib import Path

import pandas as pd
import plotly.express as px
from dash import Dash, Input, Output, dcc, html

DATA_FILE = Path(__file__).with_name("children_vaccination_cleaned.csv")
if not DATA_FILE.exists():
    raise FileNotFoundError(
        "Put children_vaccination_cleaned.csv in the same folder as app.py."
    )

df = pd.read_csv(DATA_FILE, low_memory=False)

WEIGHT = "weight"
OUTCOME = "fully_vaccinated"

VACCINES = {
    "BCG": "bcg_received",
    "DPT-containing dose 1": "dpt1_received",
    "DPT-containing dose 2": "dpt2_received",
    "DPT-containing dose 3": "dpt3_received",
    "Polio dose 1": "polio1_received",
    "Polio dose 2": "polio2_received",
    "Polio dose 3": "polio3_received",
    "Measles dose 1": "measles1_received",
}

required = [
    WEIGHT,
    OUTCOME,
    "child_age_months",
    "residence_type",
    "mother_education_level",
    "wealth_quintile",
    "household_size",
    "sstate1",
    *VACCINES.values(),
]
missing = [column for column in required if column not in df.columns]
if missing:
    raise ValueError(f"Missing expected columns: {missing}")

EDUCATION = {
    0: "No education",
    1: "Primary",
    2: "Secondary",
    3: "Higher",
}
WEALTH = {
    1: "Poorest",
    2: "Poorer",
    3: "Middle",
    4: "Richer",
    5: "Richest",
}
RESIDENCE = {1: "Urban", 2: "Rural"}
STATE_NAMES = dict(enumerate([
    "FCT-Abuja", "Benue", "Kogi", "Kwara", "Nasarawa", "Niger", "Plateau",
    "Adamawa", "Bauchi", "Borno", "Gombe", "Taraba", "Yobe", "Jigawa",
    "Kaduna", "Kano", "Katsina", "Kebbi", "Sokoto", "Zamfara", "Abia",
    "Anambra", "Ebonyi", "Enugu", "Imo", "Akwa Ibom", "Bayelsa",
    "Cross River", "Delta", "Edo", "Rivers", "Ekiti", "Lagos", "Ogun",
    "Ondo", "Osun", "Oyo",
], start=1))

def weighted_percent(data, field):
    valid = data[field].isin([0, 1]) & data[WEIGHT].notna()
    data = data.loc[valid]
    if data.empty or data[WEIGHT].sum() == 0:
        return None
    return 100 * (data[field] * data[WEIGHT]).sum() / data[WEIGHT].sum()

def grouped_coverage(data, group_field, labels=None):
    valid = data.loc[
        data[OUTCOME].isin([0, 1]) & data[WEIGHT].notna()
    ].copy()

    if valid.empty:
        return px.bar(title="No records for these filters")

    valid["_weighted_vaccinated"] = valid[OUTCOME] * valid[WEIGHT]
    summary = valid.groupby(group_field, dropna=True).agg(
        weighted_vaccinated=("_weighted_vaccinated", "sum"),
        weight_total=(WEIGHT, "sum"),
        children=(OUTCOME, "size"),
    ).reset_index()

    summary["Coverage (%)"] = (
        100 * summary["weighted_vaccinated"] / summary["weight_total"]
    )
    if labels:
        summary["Group"] = summary[group_field].map(labels)
    else:
        summary["Group"] = summary[group_field].astype(str)

    if group_field == "sstate1":
        fig = px.bar(
            summary,
            x="Coverage (%)",
            y="Group",
            orientation="h",
            range_x=[0, 100],
            text_auto=".1f",
        )
        fig.update_layout(yaxis={"categoryorder": "total ascending"})
    else:
        fig = px.bar(
            summary,
            x="Group",
            y="Coverage (%)",
            range_y=[0, 100],
            text_auto=".1f",
        )

    fig.update_layout(
        title="Fully vaccinated by " + group_field.replace("_", " "),
        xaxis_title=None,
        yaxis_title="Weighted coverage (%)",
    )
    return fig

def vaccine_chart(data):
    rows = []
    for label, field in VACCINES.items():
        value = weighted_percent(data, field)
        if value is not None:
            rows.append({"Vaccine or dose": label, "Coverage (%)": value})

    if not rows:
        return px.bar(title="No records for these filters")

    fig = px.bar(
        pd.DataFrame(rows),
        x="Coverage (%)",
        y="Vaccine or dose",
        orientation="h",
        range_x=[0, 100],
        text_auto=".1f",
        title="Weighted coverage by vaccine or dose",
    )
    fig.update_layout(yaxis={"categoryorder": "total ascending"})
    return fig

def filter_options(label, items):
    return [{"label": f"All {label}", "value": "ALL"}] + [
        {"label": name, "value": code} for code, name in items.items()
    ]

app = Dash(__name__)
server = app.server

app.layout = html.Main(
    [
        html.H1("Group 10: Child Vaccination Coverage in Nigeria"),
        html.P(
            "The extract covers children aged 12–23 months. "
            "Displayed percentages use the supplied survey weight."
        ),

        html.H2("Filters"),
        html.Div(
            [
                html.Label("Child age in months"),
                dcc.Dropdown(
                    id="age-filter",
                    options=[{"label": "All ages", "value": "ALL"}]
                    + [{"label": str(age), "value": age} for age in range(12, 24)],
                    value="ALL",
                    clearable=False,
                ),

                html.Label("Residence"),
                dcc.Dropdown(
                    id="residence-filter",
                    options=filter_options("residences", RESIDENCE),
                    value="ALL",
                    clearable=False,
                ),

                html.Label("Mother's education"),
                dcc.Dropdown(
                    id="education-filter",
                    options=filter_options("education levels", EDUCATION),
                    value="ALL",
                    clearable=False,
                ),

                html.Label("Household wealth"),
                dcc.Dropdown(
                    id="wealth-filter",
                    options=filter_options("wealth quintiles", WEALTH),
                    value="ALL",
                    clearable=False,
                ),
            ],
            style={
                "display": "grid",
                "gridTemplateColumns": "repeat(4, 1fr)",
                "gap": "12px",
                "marginBottom": "24px",
            },
        ),

      html.Section(
    [
        html.H2("Fully vaccinated with basic antigens"),
        html.P(id="coverage-kpi"),
        html.P(id="denominator"),
        html.P(
            "The supplied fully_vaccinated field matches the component fields for "
            "BCG, DPT-containing doses 1–3, polio doses 1–3, and measles dose 1."
        ),
    ],
    style={"padding": "16px", "border": "1px solid #cccccc"},
),

        dcc.Graph(id="vaccine-chart"),
        dcc.Graph(id="education-chart"),
        dcc.Graph(id="wealth-chart"),
        dcc.Graph(id="residence-chart"),
        dcc.Graph(id="household-chart"),
        dcc.Graph(id="state-chart"),

        html.P(
            "Wealth quintile is a socioeconomic proxy, not household income. "
            "The file has no direct facility-distance measure. These descriptive "
            "charts do not establish causes. Weighted percentages here do not "
            "include confidence intervals or full cluster and strata adjustments."
        ),
    ],
    style={
        "fontFamily": "Arial, sans-serif",
        "maxWidth": "1100px",
        "margin": "40px auto",
    },
)

@app.callback(
    Output("coverage-kpi", "children"),
    Output("denominator", "children"),
    Output("vaccine-chart", "figure"),
    Output("education-chart", "figure"),
    Output("wealth-chart", "figure"),
    Output("residence-chart", "figure"),
    Output("household-chart", "figure"),
    Output("state-chart", "figure"),
    Input("age-filter", "value"),
    Input("residence-filter", "value"),
    Input("education-filter", "value"),
    Input("wealth-filter", "value"),
)
def update_dashboard(age, residence, education, wealth):
    data = df.copy()

    filters = [
        (age, "child_age_months"),
        (residence, "residence_type"),
        (education, "mother_education_level"),
        (wealth, "wealth_quintile"),
    ]
    for selected, field in filters:
        if selected != "ALL":
            data = data.loc[data[field] == selected]

    coverage = weighted_percent(data, OUTCOME)
    kpi = (
        f"Weighted point estimate: {coverage:.1f}%"
        if coverage is not None
        else "Coverage unavailable for this selection."
    )

    denominator = f"Unweighted number of children: {len(data):,}"

    data["_household_band"] = pd.cut(
        data["household_size"],
        bins=[0, 4, 7, float("inf")],
        labels=["1–4 people", "5–7 people", "8 or more people"],
    )

    return (
        kpi,
        denominator,
        vaccine_chart(data),
        grouped_coverage(data, "mother_education_level", EDUCATION),
        grouped_coverage(data, "wealth_quintile", WEALTH),
        grouped_coverage(data, "residence_type", RESIDENCE),
        grouped_coverage(data, "_household_band"),
        grouped_coverage(data, "sstate1", STATE_NAMES),
    )

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8050, debug=False)