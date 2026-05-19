from langchain_text_splitters import RecursiveCharacterTextSplitter
import json
import chromadb
import os

def build_vector_store(json_path, db_path="./chroma_db"):
    print(f"Loading data from {json_path}...")
    try:
        with open(json_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except FileNotFoundError:
        print(f"Error: Could not find {json_path}. Make sure your scraper ran successfully.")
        return

    print("Initializing ChromaDB persistent client...")
    # A persistent client saves the database to your hard drive so you don't have to rebuild it every time
    client = chromadb.PersistentClient(path=db_path)
    
    # We delete the collection if it exists so we can run this script multiple times cleanly
    try:
        client.delete_collection(name="gate_knowledge")
    except ValueError:
        pass
        
    collection = client.create_collection(name="gate_knowledge")
    
    documents = []
    metadatas = []
    ids = []
    
    print("Processing documents for embeddings...")
    print("Processing documents for embeddings...")
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
        length_function=len,
    )

    documents = []
    metadatas = []
    ids = []
    
    chunk_count = 0
    for url, content in data.items():
        text = content.get("text", "")
        title = content.get("title", "")
        
        if not text.strip():
            continue
            
        # Split the long page text into smaller semantic chunks
        chunks = text_splitter.split_text(text)
        
        for i, chunk in enumerate(chunks):
            documents.append(chunk)
            metadatas.append({
                "url": url, 
                "title": title,
                "chunk_index": i
            })
            ids.append(f"doc_{chunk_count}")
            chunk_count += 1

    print(f"Created {len(documents)} text chunks from the scraped pages.")
    print(f"Adding chunks to the vector store...")
    print("(Note: This may take a minute on the first run as it downloads the embedding model)")
    
    collection.add(
    collection.add(
        documents=documents,
        metadatas=metadatas,
        ids=ids
    )
    
    print(f"\nSuccess! Vector store built at {db_path}.")
    
    # Let's run a quick sanity check to ensure the retriever works
    print("\n--- Testing the Semantic Search ---")
    test_query = "What programs are available?"
    print(f"Querying: '{test_query}'")
    
    results = collection.query(
        query_texts=[test_query],
        n_results=2
    )
    
    if results['documents'] and results['documents']:
        for i, doc in enumerate(results['documents']):
            meta = results['metadatas'][i]
            print(f"\nResult {i+1}: {meta['title']} ({meta['url']})")
            print(f"Snippet: {doc[:150]}...")
    else:
        print("No results found during the test.")

if __name__ == "__main__":
    build_vector_store("scraped_gate_data.json")
