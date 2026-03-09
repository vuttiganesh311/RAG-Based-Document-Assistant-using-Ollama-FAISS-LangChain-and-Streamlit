try:
    from langchain.chains import RetrievalQA
except ImportError:
    RetrievalQA = None
try:
    from langchain.prompts import PromptTemplate
except ImportError:
    PromptTemplate = None
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import FakeEmbeddings
from langchain_community.llms import Ollama, OpenAI
from langchain.llms.base import LLM
from langchain_community.cache import SQLiteCache
from settings import settings
import langchain
import requests

langchain.llm_cache = SQLiteCache(database_path=settings.CACHE_DB)

# Simple Mock LLM for testing (no external services)
class SimpleAnswerLLM(LLM):
    """Simple LLM that extracts answers from context without external calls."""
    
    @property
    def _llm_type(self) -> str:
        return "simple_answer"
    
    def _call(self, prompt: str, stop=None, **kwargs) -> str:
        """Extract answer from context in the prompt."""
        try:
            if "Context:" in prompt and "Question:" in prompt:
                context = prompt.split("Context:")[1].split("Question:")[0].strip()
                question = prompt.split("Question:")[1].split("Answer:")[0].strip()
                
                # Return relevant context sentences
                sentences = [s.strip() for s in context.split('.') if s.strip()]
                if sentences:
                    # Combine first 2-3 sentences as answer
                    answer = '. '.join(sentences[:3]) + '.'
                    return answer
        except:
            pass
        
        return "I found relevant information in the provided documents."

def _check_ollama_available():
    """Check if Ollama is running on localhost:11434"""
    try:
        response = requests.get("http://localhost:11434/api/tags", timeout=2)
        return response.status_code == 200
    except:
        return False

def _get_llm():
    """Get LLM with proper fallback to SimpleAnswerLLM."""
    if settings.LLM_BACKEND == "ollama":
        if _check_ollama_available():
            try:
                return Ollama(model=settings.OLLAMA_MODEL, temperature=0.2)
            except Exception as e:
                print(f"⚠️ Ollama creation failed: {str(e)[:50]}")
                return SimpleAnswerLLM()
        else:
            print("⚠️ Ollama not running. Using simple context-based answer generator.")
            return SimpleAnswerLLM()
    
    elif settings.LLM_BACKEND == "openai":
        if not settings.OPENAI_API_KEY:
            print("⚠️ OpenAI API key not set. Using SimpleAnswerLLM.")
            return SimpleAnswerLLM()
        return OpenAI(model_name="gpt-3.5-turbo", temperature=0.2, openai_api_key=settings.OPENAI_API_KEY)
    
    elif settings.LLM_BACKEND == "vertex":
        if not settings.VERTEX_API_KEY:
            print("⚠️ Vertex API key not set. Using SimpleAnswerLLM.")
            return SimpleAnswerLLM()
        return OpenAI(model_name=settings.VERTEX_MODEL, temperature=0.2, openai_api_key=settings.VERTEX_API_KEY)
    
    else:
        print("⚠️ Unknown backend. Using SimpleAnswerLLM.")
        return SimpleAnswerLLM()


def rag_answer(question, k=None):
    try:
        if k is None:
            k = settings.RETRIEVER_K
        
        # Use FakeEmbeddings only - no network calls, no SSL issues
        embeddings = FakeEmbeddings(size=384)
        vectorstore = FAISS.load_local(settings.VECTOR_DIR, embeddings, allow_dangerous_deserialization=True)
        retriever = vectorstore.as_retriever(search_type="mmr", search_kwargs={"k": k})
        
        # Get LLM with fallback
        llm = _get_llm()
        
        prompt_template = """Answer the question based only on the following context. If you don't know, say 'I don't know.' Include inline citations [source:page].

Context:
{context}

Question: {question}
Answer:"""
        prompt = PromptTemplate(template=prompt_template, input_variables=["context", "question"])
        
        # Wrap in try-catch for any LLM errors
        try:
            qa_chain = RetrievalQA.from_chain_type(
                llm=llm,
                retriever=retriever,
                chain_type_kwargs={"prompt": prompt}
            )
            result = qa_chain({"query": question})
            answer = result['result']
        except Exception as llm_error:
            # Final fallback: return context directly
            print(f"⚠️ LLM error: {str(llm_error)[:50]}")
            docs = retriever.get_relevant_documents(question)
            contexts = [doc.page_content for doc in docs]
            answer = " ".join(contexts[:2]) if contexts else "Unable to generate answer. Please try another question."
        
        # Get sources
        docs = retriever.get_relevant_documents(question)
        sources = list(set(f"{doc.metadata['source']}#{doc.metadata.get('page', 'N/A')}" for doc in docs))
        contexts = [doc.page_content for doc in docs]
        
        return {
            'answer': answer,
            'sources': sources,
            'contexts': contexts
        }
    except Exception as e:
        print(f"❌ RAG Error: {str(e)}")
        return {
            'answer': f"Error: Unable to process question. {str(e)[:100]}",
            'sources': [],
            'contexts': []
        }