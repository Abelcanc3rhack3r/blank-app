import os; os.environ["PROTOCOL_BUFFERS_PYTHON_IMPLEMENTATION"] = "python"
import streamlit as st
import os
import chromadb
from google import genai
from google.genai import types

# Must be the first Streamlit command
st.set_page_config(page_title="GATE Website Chat", layout="wide", initial_sidebar_state="expanded")

@st.cache_resource
def init_db():
    # Load ChromaDB once and cache it
    client = chromadb.PersistentClient(path="./chroma_db")
    return client.get_collection(name="gate_knowledge")

@st.cache_resource
def init_ai():
    # Load Gemini client once
    return genai.Client()

# Initialize resources
try:
    collection = init_db()
    ai_client = init_ai()
except Exception as e:
    st.error(f"Failed to load resources: {e}")
    st.stop()

# --- MAIN WINDOW: The Website ---
# Renders the live GATE website in the main panel
st.components.v1.iframe("https://www.gifted-school.com/", height=850, scrolling=True)

# --- OVERLAY: The Chatbot Sidebar ---
with st.sidebar:
    st.title("GATE Assistant")
    st.markdown("Ask me anything about the programs, admissions, or holiday camps!")
    st.divider()

    # Initialize chat history
    if "messages" not in st.session_state:
        st.session_state.messages = []

    # Display past chat messages
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    # User input
    if prompt := st.chat_input("How can I help you?"):
        
        # 1. Add user message to history and UI
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        # 2. Retrieve relevant context from ChromaDB
        with st.spinner("Searching knowledge base..."):
            results = collection.query(
                query_texts=[prompt],
                n_results=3
            )
            
            context_blocks = []
            # ChromaDB returns lists of lists for queries
            if results.get("documents") and results.get("metadatas"):
                docs = results["documents"][0]
                metas = results["metadatas"][0]

                for doc, meta in zip(docs, metas):
                    context_blocks.append(
                        f"Source URL: {meta.get('url', 'Unknown')}\nContent: {doc}"
                    )
            context_text = "\n\n".join(context_blocks)

        # 3. Construct prompt and call Gemini
        system_instruction = (
            "You are an expert chatbot assistant for the GATE (Gifted And Talented Education) school website.\n"
            "Your objective is to answer user queries accurately based ONLY on the provided Context Blocks.\n"
            "If the answer cannot be found or reasonably inferred, politely state you cannot find that specific info.\n"
            "Keep your tone professional, friendly, and helpful."
        )
        
        user_prompt = f"Context Blocks:\n{context_text}\n\nUser Question: {prompt}"

        with st.chat_message("assistant"):
            try:
                response = ai_client.models.generate_content(
                    model='gemini-3-flash-preview',
                    contents=user_prompt,
                    config=types.GenerateContentConfig(
                        system_instruction=system_instruction,
                        temperature=0.2
                    )
                )
                st.markdown(response.text)
                
                # Save to history
                st.session_state.messages.append({"role": "assistant", "content": response.text})
                
            except Exception as e:
                st.error(f"Error communicating with Gemini: {e}")
