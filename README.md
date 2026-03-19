# 🤖 Agentic Documentation RAG System

מערכת RAG מתקדמת מבוססת סוכנים (Agents) לניהול ותחקור תיעוד טכני. המערכת עושה שימוש בארכיטקטורת **Event-Driven Workflow** ומאפשרת מענה סמנטי לצד חילוץ נתונים מובנה.

## 📋 עמידה בדרישות המטלה

### שלב א' - Foundational RAG
* **Vector Database:** שימוש ב-Pinecone לאחסון וקטורי.
* **Embeddings:** שימוש במודל `embed-multilingual-v3.0` של Cohere.
* **Retrieval:** שליפת מידע על בסיס דמיון סמנטי.

### שלב ב' - Agentic Workflow Architecture
המערכת מבוססת על **LlamaIndex Workflows**:
* **Steps & Events:** ניהול שלבי השאילתה בצורה א-סינכרונית.
* **Validation:** אימות תקינות הקלט למניעת שגיאות.

### שלב ג' - Structured Data Extraction
* **Pydantic Models:** חילוץ החלטות וחוקים לסכמה מוגדרת.
* **Dynamic Routing:** זיהוי אוטומטי של בקשות לסיכום והפעלת חילוץ מובנה.

---

## 🏗️ תרשים זרימה (Workflow Diagram)

![Workflow Diagram](./images/workflow_diag.png)

---

## 🧪 דוגמאות הרצה מהמערכת (System Execution Logs)

### 🔹 מענה סמנטי ושקיפות מקורות
המערכת מזהה את שפת המשתמש ומציינת מאיזה קובץ נלקח המידע.
![Semantic Search](./images/gui_basic_query.png)

### 🔹 חילוץ נתונים מובנה (Structured Extraction)
בעת בקשת רשימה, המערכת מחלצת מידע בפורמט מסודר (החלטות/אזהרות).
![Structured Extraction](./images/structured_extraction.png)

### 🔹 מנגנון הגנה (Guardrails)
דוגמה למענה של המערכת כאשר המידע אינו קיים במסמכים:
![Guardrails](./images/guardrails_example.png)

---

## 🚀 הוראות הרצה
1. **התקנת ספריות:** `pip install llama-index llama-index-llms-cohere pinecone-client gradio python-dotenv`
2. **הגדרת מפתחות API:** יש ליצור קובץ `.env` עם `COHERE_API_KEY` ו-`PINECONE_API_KEY`.
3. **הרצת המערכת:** `python main.py`