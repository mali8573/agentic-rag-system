import os
from typing import List, Any, Optional, Union
from pydantic import BaseModel, Field
from dotenv import load_dotenv  

from llama_index.core import VectorStoreIndex, SimpleDirectoryReader, StorageContext, Settings
from llama_index.core.workflow import Workflow, Event, StartEvent, StopEvent, step
from llama_index.core.program import LLMTextCompletionProgram
from llama_index.vector_stores.pinecone import PineconeVectorStore
from llama_index.embeddings.cohere import CohereEmbedding
from llama_index.llms.cohere import Cohere
from pinecone import Pinecone
import gradio as gr

load_dotenv()  

COHERE_KEY = os.getenv("COHERE_API_KEY")
PINECONE_KEY = os.getenv("PINECONE_API_KEY")

Settings.embed_model = CohereEmbedding(model_name="embed-multilingual-v3.0", api_key=COHERE_KEY)
Settings.llm = Cohere(model="command-r-08-2024", api_key=COHERE_KEY)

class ProjectItem(BaseModel):
    category: str = Field(description="הקטגוריה של הפריט: 'החלטה', 'חוק', או 'אזהרה'")
    description: str = Field(description="תיאור תמציתי של המידע שנמצא")
    source_file: str = Field(description="שם קובץ המקור")

class ProjectSummary(BaseModel):
    items: List[ProjectItem]

pc = Pinecone(api_key=PINECONE_KEY)
pinecone_index = pc.Index("coding-agent-index")
vector_store = PineconeVectorStore(pinecone_index=pinecone_index)
storage_context = StorageContext.from_defaults(vector_store=vector_store)

documents = SimpleDirectoryReader("./my_docs").load_data()
index = VectorStoreIndex.from_documents(documents, storage_context=storage_context)

class QueryEvent(Event):
    query: str

class RetrieveEvent(Event):
    nodes: List[Any]
    query: str



class UltimateRAGWorkflow(Workflow):
    
    @step
    async def validate_and_route(self, ev: StartEvent) -> Union[QueryEvent, StopEvent]:
        query = ev.get("query")
        if not query or len(query.strip()) < 2:
            return StopEvent(result="⚠️ השאילתה קצרה מדי. אנא נסה שנית.")
        return QueryEvent(query=query)

    @step
    async def retrieve(self, ev: QueryEvent) -> Union[RetrieveEvent, StopEvent]:
        retriever = index.as_retriever(similarity_top_k=3)
        nodes = retriever.retrieve(ev.query)
        
        if not nodes:
            return StopEvent(result="מצטער, לא מצאתי מידע רלוונטי במסמכים עבור שאלה זו.")
        
        return RetrieveEvent(nodes=nodes, query=ev.query)

    @step
    async def process_generation(self, ev: RetrieveEvent) -> StopEvent:
        extraction_triggers = ["רשימה", "אילו", "summary", "list", "סיכום", "פרט", "תביא"]
        is_extraction = any(word in ev.query.lower() for word in extraction_triggers)
        
        context_text = "\n".join([n.node.get_content() for n in ev.nodes])
        
        if is_extraction:
            program = LLMTextCompletionProgram.from_defaults(
                output_cls=ProjectSummary,
                prompt_template_str=(
                    "Extract all technical decisions, rules, and warnings from the context below.\n"
                    "Context:\n{context}\n"
                    "Provide the output in a structured format."
                ),
                llm=Settings.llm
            )
            structured_data = program(context=context_text)
            
            response_text = "📋 **חילוץ נתונים מובנה מתוך המסמכים:**\n\n"
            for item in structured_data.items:
                response_text += f"🔹 **[{item.category}]** {item.description} \n"
        else:
            query_engine = index.as_query_engine(
                system_prompt="ענה על השאלה בצורה מקצועית על בסיס ההקשר בלבד. זהה את שפת השאלה וענה באותה שפה."
            )
            response = query_engine.query(ev.query)
            response_text = str(response)

        source_names = list(set([n.node.metadata.get('file_name', 'Unknown') for n in ev.nodes]))
        final_output = f"{response_text}\n\n---\n📚 **מקורות שנבדקו:** {', '.join(source_names)}"
        
        return StopEvent(result=final_output)

agent_flow = UltimateRAGWorkflow(timeout=60)

async def chat_handler(message, history):
    result = await agent_flow.run(query=message)
    return str(result)

demo = gr.ChatInterface(
    fn=chat_handler,
    title="Final Agentic RAG System 🚀",
    description="מערכת RAG שלמה הכוללת Workflow, וולידציה וחילוץ נתונים מובנה.",
)
if __name__ == "__main__":
    demo.launch(share=False) 