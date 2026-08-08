import os
from pathlib import Path

from dotenv import load_dotenv

# ============================================================
# PROJECT PATH
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

ENV_FILE = BASE_DIR / ".env"

load_dotenv(ENV_FILE)


# ============================================================
# FASTAPI IMPORTS
# ============================================================

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel


# ============================================================
# APPLICATION MODULES
# ============================================================

from .data_engine import (
    DF,
    dataset_summary,
    safe_query
)

from .gemini import (
    interpret_question,
    generate_answer
)


# ============================================================
# FASTAPI APPLICATION
# ============================================================

app = FastAPI(
    title="Property Tax AI Chatbot",
    description="AI chatbot for querying property tax Excel data",
    version="1.0.0"
)


# ============================================================
# STATIC FILES
# ============================================================

STATIC_DIR = BASE_DIR / "app" / "static"

app.mount(
    "/static",
    StaticFiles(
        directory=STATIC_DIR
    ),
    name="static"
)


# ============================================================
# REQUEST MODEL
# ============================================================

class ChatRequest(BaseModel):

    question: str


# ============================================================
# HOME PAGE
# ============================================================

@app.get("/")
def home():

    return FileResponse(
        STATIC_DIR / "index.html"
    )


# ============================================================
# HEALTH CHECK
# ============================================================

@app.get("/api/health")
def health():

    return {
        "status": "ok",
        "records": len(DF),
        "model": os.getenv(
            "GEMINI_MODEL",
            "gemini-2.5-flash"
        )
    }


# ============================================================
# DATASET SUMMARY
# ============================================================

@app.get("/api/summary")
def summary():

    return dataset_summary()


# ============================================================
# CHAT API
# ============================================================

@app.post("/api/chat")
def chat(request: ChatRequest):

    question = request.question.strip()

    # ========================================================
    # VALIDATE QUESTION
    # ========================================================

    if not question:

        raise HTTPException(
            status_code=400,
            detail="Question is required."
        )

    if len(question) > 1000:

        raise HTTPException(
            status_code=400,
            detail="Question is too long."
        )


    try:

        question_lower = question.lower()


        # ====================================================
        # DIRECT: ARREAR TAX
        # ====================================================

        if (
            "arrear tax" in question_lower
            and (
                "how much" in question_lower
                or "total" in question_lower
                or "pending" in question_lower
            )
            and "locality" not in question_lower
            and "circle" not in question_lower
        ):

            print(
                "Using direct Pandas calculation: Arrear Tax"
            )

            total = float(
                DF["Arrear Tax"].sum()
            )

            result = {

                "records_matched":
                    len(DF),

                "value":
                    round(
                        total,
                        2
                    ),

                "aggregation":
                    "sum_arrear_tax",

                "records": []
            }

            answer = (
                f"The total pending arrear tax "
                f"is ₹{total:,.2f}."
            )

            return {

                "answer":
                    answer,

                "query_plan": {

                    "aggregation":
                        "sum_arrear_tax"
                },

                "result":
                    result
            }


        # ====================================================
        # DIRECT: TOTAL DUES
        # ====================================================

        if (
            "total dues" in question_lower
            and (
                "how much" in question_lower
                or "total" in question_lower
            )
            and "locality" not in question_lower
            and "circle" not in question_lower
        ):

            print(
                "Using direct Pandas calculation: Total Dues"
            )

            total = float(
                DF["Total Dues"].sum()
            )

            result = {

                "records_matched":
                    len(DF),

                "value":
                    round(
                        total,
                        2
                    ),

                "aggregation":
                    "sum_total_dues",

                "records": []
            }

            answer = (
                f"The total property tax dues "
                f"are ₹{total:,.2f}."
            )

            return {

                "answer":
                    answer,

                "query_plan": {

                    "aggregation":
                        "sum_total_dues"
                },

                "result":
                    result
            }


        # ====================================================
        # DIRECT: TOTAL DEMAND
        # ====================================================

        if (
            "total demand" in question_lower
            and (
                "how much" in question_lower
                or "total" in question_lower
            )
            and "locality" not in question_lower
            and "circle" not in question_lower
        ):

            print(
                "Using direct Pandas calculation: Total Demand"
            )

            total = float(
                DF["TOTAL_DEMAND"].sum()
            )

            result = {

                "records_matched":
                    len(DF),

                "value":
                    round(
                        total,
                        2
                    ),

                "aggregation":
                    "sum_total_demand",

                "records": []
            }

            answer = (
                f"The total property tax demand "
                f"is ₹{total:,.2f}."
            )

            return {

                "answer":
                    answer,

                "query_plan": {

                    "aggregation":
                        "sum_total_demand"
                },

                "result":
                    result
            }


        # ====================================================
        # DIRECT: PROPERTY COUNT
        # ====================================================

        if (
            (
                "how many properties"
                in question_lower

                or

                "number of properties"
                in question_lower

                or

                "property count"
                in question_lower
            )

            and "locality"
            not in question_lower

            and "circle"
            not in question_lower
        ):

            print(
                "Using direct Pandas calculation: Property Count"
            )

            count = len(DF)

            result = {

                "records_matched":
                    count,

                "value":
                    count,

                "aggregation":
                    "count",

                "records": []
            }

            answer = (
                f"There are {count:,} "
                f"properties in the dataset."
            )

            return {

                "answer":
                    answer,

                "query_plan": {

                    "aggregation":
                        "count"
                },

                "result":
                    result
            }


        # ====================================================
        # DIRECT: HIGHEST TOTAL DUES BY LOCALITY
        # ====================================================

        if (
            (
                "highest total dues"
                in question_lower

                or

                "highest dues"
                in question_lower

                or

                "maximum total dues"
                in question_lower

                or

                "maximum dues"
                in question_lower

                or

                "locality has the highest"
                in question_lower

                or

                "locality with the highest"
                in question_lower
            )

            and "locality"
            in question_lower
        ):

            print(
                "Using direct Pandas locality analysis"
            )


            # ------------------------------------------------
            # Check required fields
            # ------------------------------------------------

            if (
                "LOCALITY_NAME"
                not in DF.columns
            ):

                raise Exception(
                    "LOCALITY_NAME column "
                    "not found in Excel."
                )


            if (
                "Total Dues"
                not in DF.columns
            ):

                raise Exception(
                    "Total Dues column "
                    "not found in Excel."
                )


            # ------------------------------------------------
            # Group by locality
            # ------------------------------------------------

            grouped = (

                DF

                .groupby(
                    "LOCALITY_NAME",
                    dropna=False
                )

                .agg(

                    property_count=(
                        "PTIN",
                        "count"
                    ),

                    total_dues=(
                        "Total Dues",
                        "sum"
                    )
                )

                .reset_index()
            )


            # ------------------------------------------------
            # Remove blank locality names
            # ------------------------------------------------

            grouped = grouped[
                grouped[
                    "LOCALITY_NAME"
                ]
                .astype(str)
                .str.strip()
                .ne("")
            ]


            if len(grouped) == 0:

                return {

                    "answer":
                        "No locality information "
                        "was found in the dataset.",

                    "query_plan": {

                        "group_by":
                            "LOCALITY_NAME"
                    },

                    "result": {

                        "grouped": []
                    }
                }


            # ------------------------------------------------
            # Sort highest dues first
            # ------------------------------------------------

            grouped = grouped.sort_values(

                by="total_dues",

                ascending=False
            )


            # ------------------------------------------------
            # Highest locality
            # ------------------------------------------------

            highest = grouped.iloc[0]


            locality = str(
                highest[
                    "LOCALITY_NAME"
                ]
            )


            total_dues = float(
                highest[
                    "total_dues"
                ]
            )


            property_count = int(
                highest[
                    "property_count"
                ]
            )


            # ------------------------------------------------
            # Top 10 localities
            # ------------------------------------------------

            top10 = grouped.head(
                10
            ).copy()


            top10[
                "total_dues"
            ] = (
                top10[
                    "total_dues"
                ]
                .round(2)
            )


            top10_records = (

                top10

                .to_dict(
                    orient="records"
                )
            )


            # ------------------------------------------------
            # Answer
            # ------------------------------------------------

            answer = (

                f"{locality} has the highest "
                f"total dues of "
                f"₹{total_dues:,.2f}, "
                f"across "
                f"{property_count:,} properties."
            )


            print(
                "Highest locality:",
                locality
            )

            print(
                "Highest total dues:",
                total_dues
            )


            return {

                "answer":
                    answer,

                "query_plan": {

                    "group_by":
                        "LOCALITY_NAME",

                    "aggregation":
                        "sum_total_dues",

                    "sort":
                        "descending"
                },

                "result": {

                    "highest_locality":
                        locality,

                    "highest_total_dues":
                        round(
                            total_dues,
                            2
                        ),

                    "property_count":
                        property_count,

                    "top_localities":
                        top10_records
                }
            }


        # ====================================================
        # DIRECT: HIGHEST TOTAL DUES BY CIRCLE
        # ====================================================

        if (
            (
                "highest total dues"
                in question_lower

                or

                "highest dues"
                in question_lower

                or

                "maximum total dues"
                in question_lower

                or

                "maximum dues"
                in question_lower
            )

            and "circle"
            in question_lower
        ):

            print(
                "Using direct Pandas circle analysis"
            )


            grouped = (

                DF

                .groupby(
                    "CIRCLE_NAME",
                    dropna=False
                )

                .agg(

                    property_count=(
                        "PTIN",
                        "count"
                    ),

                    total_dues=(
                        "Total Dues",
                        "sum"
                    )
                )

                .reset_index()
            )


            grouped = grouped.sort_values(

                by="total_dues",

                ascending=False
            )


            highest = grouped.iloc[0]


            circle = str(
                highest[
                    "CIRCLE_NAME"
                ]
            )


            total_dues = float(
                highest[
                    "total_dues"
                ]
            )


            property_count = int(
                highest[
                    "property_count"
                ]
            )


            top10 = grouped.head(
                10
            ).copy()


            top10[
                "total_dues"
            ] = (
                top10[
                    "total_dues"
                ]
                .round(2)
            )


            return {

                "answer": (

                    f"{circle} has the highest "
                    f"total dues of "
                    f"₹{total_dues:,.2f}, "
                    f"across "
                    f"{property_count:,} properties."
                ),

                "query_plan": {

                    "group_by":
                        "CIRCLE_NAME",

                    "aggregation":
                        "sum_total_dues"
                },

                "result": {

                    "highest_circle":
                        circle,

                    "highest_total_dues":
                        round(
                            total_dues,
                            2
                        ),

                    "property_count":
                        property_count,

                    "top_circles":
                        top10.to_dict(
                            orient="records"
                        )
                }
            }


        # ====================================================
        # DIRECT: HIGHEST DUES BY USAGE
        # ====================================================

        if (
            (
                "highest total dues"
                in question_lower

                or

                "highest dues"
                in question_lower

                or

                "maximum total dues"
                in question_lower

                or

                "maximum dues"
                in question_lower
            )

            and (
                "usage"
                in question_lower

                or

                "category"
                in question_lower
            )
        ):

            print(
                "Using direct Pandas usage analysis"
            )


            grouped = (

                DF

                .groupby(
                    "USAGE",
                    dropna=False
                )

                .agg(

                    property_count=(
                        "PTIN",
                        "count"
                    ),

                    total_dues=(
                        "Total Dues",
                        "sum"
                    )
                )

                .reset_index()
            )


            grouped = grouped.sort_values(

                by="total_dues",

                ascending=False
            )


            highest = grouped.iloc[0]


            usage = str(
                highest["USAGE"]
            )


            total_dues = float(
                highest["total_dues"]
            )


            property_count = int(
                highest["property_count"]
            )


            return {

                "answer": (

                    f"{usage} has the highest "
                    f"total dues of "
                    f"₹{total_dues:,.2f}, "
                    f"across "
                    f"{property_count:,} properties."
                ),

                "query_plan": {

                    "group_by":
                        "USAGE",

                    "aggregation":
                        "sum_total_dues"
                },

                "result": {

                    "highest_usage":
                        usage,

                    "highest_total_dues":
                        round(
                            total_dues,
                            2
                        ),

                    "property_count":
                        property_count,

                    "top_usage":
                        grouped.head(10).to_dict(
                            orient="records"
                        )
                }
            }


        # ====================================================
        # GEMINI QUERY PLANNER
        # ====================================================

        print(
            "\nUser Question:",
            question
        )


        plan = interpret_question(
            question
        )


        print(
            "Gemini Query Plan:",
            plan
        )


        # ====================================================
        # EXECUTE QUERY USING PANDAS
        # ====================================================

        result = safe_query(
            plan
        )


        print(
            "Query Result:",
            result
        )


        # ====================================================
        # GEMINI GENERATES ANSWER
        # ====================================================

        answer = generate_answer(
            question,
            result
        )


        print(
            "Gemini Answer:",
            answer
        )


        return {

            "answer":
                answer,

            "query_plan":
                plan,

            "result":
                result
        }


    # ========================================================
    # ERROR HANDLING
    # ========================================================

    except Exception as exc:

        print()

        print(
            "=" * 70
        )

        print(
            "CHATBOT ERROR"
        )

        print(
            "=" * 70
        )

        print(
            repr(exc)
        )

        print(
            "=" * 70
        )

        print()


        raise HTTPException(

            status_code=500,

            detail=(
                "Unable to process the question. "
                "Check the server terminal for details."
            )
        )


# ============================================================
# SERVER ENTRY POINT
# ============================================================

if __name__ == "__main__":

    import uvicorn

    uvicorn.run(

        "app.main:app",

        host="127.0.0.1",

        port=8000,

        reload=True
    )