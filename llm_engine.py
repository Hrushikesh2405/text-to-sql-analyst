import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import BaseModel, Field

load_dotenv()

class SQLGenerationResponse(BaseModel):
    sql_query: str = Field(description="Valid, read-only SQLite SELECT query answering the user's question.")
    explanation: str = Field(description="Brief explanation of the tables, joins, and filters used.")

class LLMEngine:
    def __init__(self, model_name: str = "gemini-3.5-flash-lite"):
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY not found in .env file.")
        self.client = genai.Client(api_key=api_key)
        self.model_name = model_name

    def generate_sql(self, question: str, schema: str, error_context: str = "") -> SQLGenerationResponse:
        prompt = f"""
You are an expert Senior Data Analyst writing SQLite queries for a multi-table Indian e-commerce database (covering 2023 to 2025).

Database Schema:
{schema}

Business Rules:
- Use the exact table and column names provided in the Database Schema above.
- Exclude cancelled or returned orders when calculating net revenue, sales, or profit unless the user specifically asks about cancellations or returns.
- Use SQLite date functions like strftime('%Y', ...) or strftime('%Y-%m', ...) for yearly and monthly trends.
- Always include descriptive names (such as product_name, category, city, or customer name) alongside IDs in SELECT outputs.
- Limit raw detail lists to 25 rows unless the user asks for a specific number.
- Write strictly read-only SQLite SELECT or WITH queries.
"""
        if error_context:
            prompt += f"\nPrevious Query Failed With Error:\n{error_context}\nFix the SQL syntax or column names and return a valid SQLite query.\n"

        prompt += f"\nUser Question: {question}"

        response = self.client.models.generate_content(
            model=self.model_name,
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=SQLGenerationResponse,
                temperature=0.1,
            ),
        )
        return SQLGenerationResponse.model_validate_json(response.text)

    def summarize_results(self, question: str, sql_query: str, columns: list, rows: list) -> str:
        if not rows:
            return "No matching records were found in the database for your question."

        preview_rows = rows[:25]
        prompt = f"""
You are an Executive Business Data Analyst presenting insights to a stakeholder.

User Question: {question}
Executed SQL Query:
{sql_query}

Columns: {columns}
Query Results (showing up to 25 rows out of {len(rows)} total):
{preview_rows}

Instructions:
- Provide a clear, concise, executive-ready answer directly addressing the user's question.
- Format Indian Rupee monetary amounts cleanly using ₹ and Indian numbering/commas (or Lakhs/Crores where helpful).
- Highlight key trends, top performers, or comparisons using bullet points and bold text.
- Do not mention internal SQL mechanics unless relevant to explaining a metric.
"""
        response = self.client.models.generate_content(
            model=self.model_name,
            contents=prompt,
            config=types.GenerateContentConfig(temperature=0.3),
        )
        return response.text.strip()