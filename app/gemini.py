import os
import json

from google import genai
from google.genai import types


API_KEY = os.getenv("GEMINI_API_KEY")

MODEL = os.getenv(
    "GEMINI_MODEL",
    "gemini-2.5-flash"
)


if not API_KEY:
    raise RuntimeError(
        "GEMINI_API_KEY is missing from .env"
    )


client = genai.Client(
    api_key=API_KEY
)


def interpret_question(question):

    prompt = f"""
You are a property tax query planner.

Convert the user's question into JSON.

Available fields:

CIRCLE_NO
CIRCLE_NAME
PTIN
OWNER_NAME
VC_ONRDOORNO
LOCALITY_NAME
MOBILE_NO
I_DCKTNO
USAGE
PLINTH_AREA
TOTAL_DEMAND
YEALRY_TAX
Arrear Tax
Arrear Interest
Current Tax
Current Interest
Cheque Bounce Penalty
Total Dues
LOCATION_EPSG4326

Possible aggregation values:

count
sum_total_dues
sum_total_demand
sum_arrear_tax
sum_current_tax
avg_plinth_area
max_total_dues
min_total_dues

Possible group_by:

CIRCLE_NAME
LOCALITY_NAME
USAGE

Examples:

Question:
How many properties are there?

JSON:
{{
    "filters": {{}},
    "numeric_conditions": [],
    "aggregation": "count",
    "group_by": null
}}

Question:
How much arrear tax is pending?

JSON:
{{
    "filters": {{}},
    "numeric_conditions": [],
    "aggregation": "sum_arrear_tax",
    "group_by": null
}}

Question:
What is the total dues?

JSON:
{{
    "filters": {{}},
    "numeric_conditions": [],
    "aggregation": "sum_total_dues",
    "group_by": null
}}

Question:
Show properties in Banjara Hills

JSON:
{{
    "filters": {{
        "LOCALITY_NAME": "Banjara Hills"
    }},
    "numeric_conditions": [],
    "aggregation": null,
    "group_by": null
}}

Question:
{question}

Return ONLY valid JSON.
"""

    response = client.models.generate_content(
        model=MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(
            temperature=0
        )
    )

    text = response.text.strip()

    # Remove markdown code fences if Gemini adds them
    if text.startswith("```"):
        text = text.replace("```json", "")
        text = text.replace("```", "")
        text = text.strip()

    return json.loads(text)


def generate_answer(
    question,
    query_result
):

    prompt = f"""
You are a property tax data assistant.

Answer the user's question using ONLY
the supplied query result.

Do not invent any numbers.

Use Indian number formatting.

If records_matched is zero,
say that no matching records were found.

Question:

{question}

Query Result:

{json.dumps(
    query_result,
    ensure_ascii=False,
    default=str
)}

Give a concise answer.
"""

    response = client.models.generate_content(

        model=MODEL,

        contents=prompt,

        config=types.GenerateContentConfig(
            temperature=0.2
        )
    )

    return response.text.strip()