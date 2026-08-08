import os
from pathlib import Path

import pandas as pd


# ============================================================
# BASE DIRECTORY
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent


# ============================================================
# EXCEL FILE PATH
# ============================================================

EXCEL_PATH = Path(
    os.getenv(
        "EXCEL_PATH",
        BASE_DIR / "data" / "property_tax.xlsx"
    )
)


# ============================================================
# COLUMN ALIASES
# ============================================================

COLUMN_ALIASES = {

    "circle": "CIRCLE_NAME",
    "circle no": "CIRCLE_NO",
    "circle number": "CIRCLE_NO",

    "ptin": "PTIN",

    "owner": "OWNER_NAME",
    "owner name": "OWNER_NAME",

    "door": "VC_ONRDOORNO",
    "door number": "VC_ONRDOORNO",

    "locality": "LOCALITY_NAME",

    "area": "PLINTH_AREA",
    "plinth area": "PLINTH_AREA",

    "usage": "USAGE",

    "mobile": "MOBILE_NO",

    "demand": "TOTAL_DEMAND",
    "total demand": "TOTAL_DEMAND",

    "yearly tax": "YEALRY_TAX",

    "arrear tax": "Arrear Tax",
    "arrear interest": "Arrear Interest",

    "current tax": "Current Tax",
    "current interest": "Current Interest",

    "cheque bounce": "Cheque Bounce Penalty",

    "total dues": "Total Dues",
}


# ============================================================
# LOAD EXCEL DATA
# ============================================================

def load_data():

    if not EXCEL_PATH.exists():

        raise FileNotFoundError(
            f"Excel file not found: {EXCEL_PATH}"
        )

    print(
        f"Loading Excel file: {EXCEL_PATH}"
    )

    df = pd.read_excel(
        EXCEL_PATH
    )

    # Clean column names
    df.columns = [
        str(column).strip()
        for column in df.columns
    ]

    print(
        f"Excel records loaded: {len(df)}"
    )

    print(
        "Columns:",
        list(df.columns)
    )

    # ========================================================
    # NUMERIC COLUMNS
    # ========================================================

    numeric_columns = [

        "CIRCLE_NO",

        "PLINTH_AREA",

        "TOTAL_DEMAND",

        "YEALRY_TAX",

        "Arrear Tax",

        "Arrear Interest",

        "Current Tax",

        "Current Interest",

        "Cheque Bounce Penalty",

        "Total Dues",
    ]

    for column in numeric_columns:

        if column in df.columns:

            df[column] = pd.to_numeric(
                df[column],
                errors="coerce"
            ).fillna(0)

    return df


# ============================================================
# GLOBAL DATAFRAME
# ============================================================

DF = load_data()


# ============================================================
# MONEY FORMAT
# ============================================================

def _money(value):

    return round(
        float(value),
        2
    )


# ============================================================
# DATASET SUMMARY
# ============================================================

def dataset_summary():

    return {

        "records":
            int(len(DF)),

        "columns":
            list(DF.columns),

        "total_demand":
            _money(
                DF["TOTAL_DEMAND"].sum()
            ),

        "total_dues":
            _money(
                DF["Total Dues"].sum()
            ),

        "arrear_tax":
            _money(
                DF["Arrear Tax"].sum()
            ),

        "current_tax":
            _money(
                DF["Current Tax"].sum()
            ),
    }


# ============================================================
# SAFE QUERY
# ============================================================

def safe_query(operation: dict):
    """
    Executes a restricted JSON query.

    No arbitrary Python code
    No arbitrary SQL
    """

    df = DF.copy()


    # ========================================================
    # FILTERS
    # ========================================================

    filters = operation.get(
        "filters",
        {}
    ) or {}


    for key, value in filters.items():

        column = COLUMN_ALIASES.get(
            str(key).lower(),
            key
        )

        # Ignore unknown columns
        if column not in df.columns:
            continue

        # Ignore empty values
        if value in (None, ""):
            continue


        # ----------------------------------------------------
        # TEXT FILTERS
        # ----------------------------------------------------

        text_columns = [

            "CIRCLE_NAME",

            "LOCALITY_NAME",

            "OWNER_NAME",

            "PTIN",

            "USAGE",

            "VC_ONRDOORNO",

            "MOBILE_NO",

            "I_DCKTNO",
        ]


        if column in text_columns:

            df = df[
                df[column]
                .astype(str)
                .str.contains(
                    str(value),
                    case=False,
                    na=False
                )
            ]


        # ----------------------------------------------------
        # CIRCLE NUMBER
        # ----------------------------------------------------

        elif column == "CIRCLE_NO":

            try:

                circle_number = int(
                    value
                )

                df = df[
                    df[column]
                    == circle_number
                ]

            except Exception:

                pass


    # ========================================================
    # NUMERIC CONDITIONS
    # ========================================================

    conditions = operation.get(
        "numeric_conditions",
        []
    ) or {}


    allowed_numeric = {

        "PLINTH_AREA",

        "TOTAL_DEMAND",

        "YEALRY_TAX",

        "Arrear Tax",

        "Arrear Interest",

        "Current Tax",

        "Current Interest",

        "Cheque Bounce Penalty",

        "Total Dues",

        "CIRCLE_NO",
    }


    # Ensure conditions is a list
    if not isinstance(
        conditions,
        list
    ):

        conditions = []


    for condition in conditions:

        column = condition.get(
            "column"
        )

        operator = condition.get(
            "operator"
        )

        value = condition.get(
            "value"
        )


        # ----------------------------------------------------
        # Validate column
        # ----------------------------------------------------

        if column not in allowed_numeric:

            continue


        if column not in df.columns:

            continue


        # ----------------------------------------------------
        # Convert value
        # ----------------------------------------------------

        try:

            value = float(
                value
            )

        except Exception:

            continue


        # ----------------------------------------------------
        # Apply condition
        # ----------------------------------------------------

        if operator == ">":

            df = df[
                df[column] > value
            ]


        elif operator == ">=":

            df = df[
                df[column] >= value
            ]


        elif operator == "<":

            df = df[
                df[column] < value
            ]


        elif operator == "<=":

            df = df[
                df[column] <= value
            ]


        elif operator == "=":

            df = df[
                df[column] == value
            ]


    # ========================================================
    # AGGREGATION
    # ========================================================

    aggregation = operation.get(
        "aggregation"
    )

    group_by = operation.get(
        "group_by"
    )


    result = {

        "records_matched":
            int(len(df)),

        "filters_applied":
            filters,
    }


    # ========================================================
    # ALLOWED AGGREGATIONS
    # ========================================================

    allowed_aggregations = {

        "count",

        "sum_total_dues",

        "sum_total_demand",

        "sum_arrear_tax",

        "sum_current_tax",

        "avg_plinth_area",

        "max_total_dues",

        "min_total_dues",
    }


    if aggregation not in allowed_aggregations:

        aggregation = None


    # ========================================================
    # COUNT
    # ========================================================

    if aggregation == "count":

        result["value"] = int(
            len(df)
        )


    # ========================================================
    # TOTAL DUES
    # ========================================================

    elif aggregation == "sum_total_dues":

        result["value"] = _money(
            df["Total Dues"].sum()
        )


    # ========================================================
    # TOTAL DEMAND
    # ========================================================

    elif aggregation == "sum_total_demand":

        result["value"] = _money(
            df["TOTAL_DEMAND"].sum()
        )


    # ========================================================
    # ARREAR TAX
    # ========================================================

    elif aggregation == "sum_arrear_tax":

        result["value"] = _money(
            df["Arrear Tax"].sum()
        )


    # ========================================================
    # CURRENT TAX
    # ========================================================

    elif aggregation == "sum_current_tax":

        result["value"] = _money(
            df["Current Tax"].sum()
        )


    # ========================================================
    # AVERAGE PLINTH AREA
    # ========================================================

    elif aggregation == "avg_plinth_area":

        if len(df) > 0:

            result["value"] = _money(
                df["PLINTH_AREA"].mean()
            )

        else:

            result["value"] = 0


    # ========================================================
    # MAXIMUM TOTAL DUES
    # ========================================================

    elif aggregation == "max_total_dues":

        if len(df) > 0:

            result["value"] = _money(
                df["Total Dues"].max()
            )

        else:

            result["value"] = 0


    # ========================================================
    # MINIMUM TOTAL DUES
    # ========================================================

    elif aggregation == "min_total_dues":

        if len(df) > 0:

            result["value"] = _money(
                df["Total Dues"].min()
            )

        else:

            result["value"] = 0


    # ========================================================
    # GROUP BY
    # ========================================================

    allowed_groups = [

        "CIRCLE_NAME",

        "LOCALITY_NAME",

        "USAGE",
    ]


    if group_by in allowed_groups:

        grouped = (

            df
            .groupby(
                group_by,
                dropna=False
            )
            .agg(

                properties=(
                    "PTIN",
                    "count"
                ),

                total_dues=(
                    "Total Dues",
                    "sum"
                ),

                total_demand=(
                    "TOTAL_DEMAND",
                    "sum"
                ),
            )
            .reset_index()
        )


        # Round monetary fields

        grouped[
            "total_dues"
        ] = grouped[
            "total_dues"
        ].round(2)


        grouped[
            "total_demand"
        ] = grouped[
            "total_demand"
        ].round(2)


        result["grouped"] = (

            grouped
            .fillna("")
            .to_dict(
                orient="records"
            )
        )


    # ========================================================
    # RECORDS
    # ========================================================

    result["records"] = (

        df
        .head(100)
        .fillna("")
        .to_dict(
            orient="records"
        )
    )


    return result