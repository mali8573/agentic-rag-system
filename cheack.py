import os
import cohere
from dotenv import load_dotenv

load_dotenv()


COHERE_KEY = os.getenv("COHERE_API_KEY")

if not COHERE_KEY:
    print("❌ שגיאה: מפתח ה-API לא נמצא. וודא שיש קובץ .env עם COHERE_API_KEY")
else:

    co = cohere.Client(api_key=COHERE_KEY)

   
    models_response = co.models.list()

    print("--- הנה מה שקיבלנו מהשרת ---")
   
    for model in models_response.models:
        print(f"Model Name: {model.name} | Context Length: {model.context_length}")