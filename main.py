import os
from typing import Dict, Any
from database import DatabaseManager
from llm_engine import LLMEngine

class TextToSQLAnalyst:
    def __init__(self, db_name: str = "real_ecommerce.db", max_retries: int = 3):
        if not os.path.exists(db_name):
            raise FileNotFoundError(f"Database '{db_name}' not found. Run 'py load_real_data.py' first.")
        self.db = DatabaseManager(db_name=db_name)
        self.llm = LLMEngine()
        self.max_retries = max_retries
        self.schema = self.db.get_schema_description()

    def ask(self, question: str) -> Dict[str, Any]:
        error_context = ""
        last_sql = ""

        for attempt in range(1, self.max_retries + 1):
            try:
                generated = self.llm.generate_sql(
                    question=question,
                    schema=self.schema,
                    error_context=error_context
                )
                last_sql = generated.sql_query
                columns, rows = self.db.execute_safe_query(last_sql)
                answer = self.llm.summarize_results(
                    question=question,
                    sql_query=last_sql,
                    columns=columns,
                    rows=rows
                )
                return {
                    "success": True,
                    "question": question,
                    "sql_query": last_sql,
                    "explanation": generated.explanation,
                    "columns": columns,
                    "rows": rows,
                    "answer": answer,
                    "attempts": attempt
                }
            except Exception as e:
                error_context = f"SQL: {last_sql}\nError: {str(e)}"

        return {
            "success": False,
            "question": question,
            "sql_query": last_sql,
            "explanation": "",
            "columns": [],
            "rows": [],
            "answer": f"Unable to generate a valid query after {self.max_retries} attempts. Last error: {error_context}",
            "attempts": self.max_retries
        }

if __name__ == "__main__":
    analyst = TextToSQLAnalyst()
    print("Text-to-SQL E-Commerce Analyst Ready! Type 'exit' to quit.\n")
    while True:
        user_q = input("Ask a question: ").strip()
        if user_q.lower() in ("exit", "quit"):
            break
        if not user_q:
            continue
        result = analyst.ask(user_q)
        print(f"\n[Attempts: {result['attempts']}]")
        print(f"Generated SQL:\n{result['sql_query']}\n")
        print(f"AI Answer:\n{result['answer']}\n")
        print("-" * 60)