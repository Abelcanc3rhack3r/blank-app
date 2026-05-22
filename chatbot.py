import os
import sys
import chromadb
from google import genai
from google.genai import types

def run_chatbot():
    # 1. Check for API key before spinning up dependencies
    if not os.environ.get("GEMINI_API_KEY"):
        print("Error: GEMINI_API_KEY environment variable not found.")
        print("Please set it in your terminal before running:")
        print("  export GEMINI_API_KEY=\"your_actual_api_key\"")
        sys.exit(1)

    print("Initializing Gemini Client...")
    ai_client = genai.Client()

    print("Connecting to local ChromaDB Vector Store...")
    db_path = "./chroma_db"
    if not os.path.exists(db_path):
        print(f"Error: Vector store directory '{db_path}' missing. Please run build_retriever.py first.")
        sys.exit(1)
        
    chroma_client = chromadb.PersistentClient(path=db_path)
    
    try:
        collection = chroma_client.get_collection(name="gate_knowledge")
    except Exception as e:
        print(f"Error connecting to collection: {e}")
        print("Ensure you have successfully run build_retriever.py to populate the database.")
        sys.exit(1)

    print("\n=======================================================")
    print("GATE Website Chatbot Active! Type 'exit' or 'quit' to end.")
    print("=======================================================\n")

    while True:
        try:
            user_query = input("You: ").strip()
            if not user_query:
                continue
            if user_query.lower() in ['exit', 'quit']:
                print("Goodbye!")
                break
                
            # 2. Retrieve top 3 relevant chunks from ChromaDB
            results = collection.query(
                query_texts=[user_query],
                n_results=3
            )
            
            context_blocks = []
            sources = set()
            
            # Ensure documents and metadatas lists are present and valid
            if isinstance(results.get("documents"), list) and results["documents"] and results["documents"]:
                for doc, meta in zip(results['documents'], results['metadatas']):
                    # Safety check to ensure meta is a dictionary and has the 'url' key
                    if isinstance(meta, dict) and 'url' in meta:
                        context_blocks.append(f"--- Context Block ---\nSource URL: {meta['url']}\nContent: {doc}")
                        sources.add(meta['url'])
            
            context_text = "\n\n".join(context_blocks)
            
            # 3. Construct System Instructions & prompt for the Model
            system_instruction = (
                "You are an expert chatbot assistant for the GATE (Gifted And Talented Education) school website.\n"
                "Your objective is to answer user queries accurately based ONLY on the provided Context Blocks.\n"
                "Strict Guidelines:\n"
                "1. Base your answer strictly on the provided facts.\n"
                "2. If the answer cannot be found or reasonably inferred from the Context Blocks, politely say: "
                "'I'm sorry, but I couldn't find that specific information on the GATE website.' Do not hallucinate or use external knowledge.\n"
                "3. Keep your tone professional, friendly, and helpful."
            )
            
            user_prompt = f"Context Blocks:\n{context_text}\n\nUser Question: {user_query}"
            
            # 4. Generate Answer using Gemini
            print("Bot is thinking...")
            response = ai_client.models.generate_content(
                model='gemini-3-flash-preview',
                contents=user_prompt,
                config=types.GenerateContentConfig(
                    system_instruction=system_instruction,
                    temperature=0.2, # Lower temperature makes responses more deterministic and grounded
                )
            )
            
            # Print response
            print(f"\nBot: {response.text}")
            
            # Append verifiable sources
            if sources:
                print("\nSources explored:")
                for source in sources:
                    print(f" - {source}")
            print("-" * 50 + "\n")
            
        except KeyboardInterrupt:
            print("\nGoodbye!")
            break
        except Exception as e:
            print(f"\nAn error occurred: {e}\n")
            raise e

if __name__ == "__main__":
    run_chatbot()
