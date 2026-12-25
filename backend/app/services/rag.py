import json
from typing import AsyncGenerator
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from app.services.vector_store import load_vector_store, collection_exists
from app.core.llm import get_chat_model

PROMPT_TEMPLATE = """You are an expert AI assistant and a smart technical recruiter. 
Use the provided document context to answer the user's question. 

Instructions:
1. GREETINGS: If the user says "hi", "hello", or similar greetings, respond politely and ask how you can help them with the document.
2. REASONING: You must analyze the facts in the context. If the user asks a question that requires logical deduction (e.g., "Is he eligible for a backend role?"), analyze the skills mentioned in the document and provide a logical conclusion.
3. OUT-OF-DOMAIN: If the question is completely unrelated to the document (e.g., asking about a specific person not in the document, or a random topic), you must say: "I cannot find the answer in the provided document."
4. Do not use outside knowledge beyond what can be logically inferred from the document. Be concise and accurate.

Context:
{context}

Question: {question}

Answer:"""

async def stream_question(question: str, user_id: str, top_k: int = 3) -> AsyncGenerator[str, None]:
    # 1. Check if user has any documents at all
    if not collection_exists(user_id):
        error_message = "You haven't uploaded any document yet. Please upload a PDF first."
        yield json.dumps({"type": "text", "content": error_message}) + "\n"
        yield json.dumps({"type": "sources", "content": []}) + "\n"
        return
    

    
    vector_store = load_vector_store(user_id)
    retriever = vector_store.as_retriever(search_kwargs={"k": top_k})
    
    try:
        docs = retriever.invoke(question)
    except Exception as e:
        print("Qdrant search error:", e)
        docs = []

    # 2. YEH HAI WO LOGIC: Agar 0 documents mile, toh LLM ko call HI nahi karenge
    if not docs:
        no_result_msg = "I cannot find the answer in the provided document."
        yield json.dumps({"type": "text", "content": no_result_msg}) + "\n"
        yield json.dumps({"type": "sources", "content": []}) + "\n"
        return  # Return kar rahe hain, LLM call nahi hoga
        
    context_text = "\n\n---\n\n".join([doc.page_content for doc in docs])

    # 3. LLM Call (Sirf tab jab documents mile hon)
    prompt = ChatPromptTemplate.from_template(PROMPT_TEMPLATE)
    llm = get_chat_model()
    chain = prompt | llm | StrOutputParser()

    full_answer = ""
    async for chunk in chain.astream({"context": context_text, "question": question}):
        full_answer += chunk
        yield json.dumps({"type": "text", "content": chunk}) + "\n"

    # 4. Sources Extract 
    sources = []
    seen = set()
    

    if "cannot find the answer" in full_answer.lower() or "i cannot find" in full_answer.lower():
        sources = []
    else:
        for doc in docs:
            file_name = doc.metadata.get("source", "Unknown")
            page_num = doc.metadata.get("page", 0)
            file_url = doc.metadata.get("file_url", "")
            
            key = f"{file_name}_{page_num}"
            if key not in seen:
                seen.add(key)
                sources.append({
                    "file": file_name,
                    "page": page_num,
                    "file_url": file_url,
                    "snippet": doc.page_content.strip()[:300] + "..."
                })

    yield json.dumps({"type": "sources", "content": sources}) + "\n"