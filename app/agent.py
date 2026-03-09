from rag_chain import rag_answer

def agent_answer(question):
    """Simplified agent that uses RAG directly."""
    try:
        result = rag_answer(question)
        return result.get('answer', f"Unable to answer: {question}")
    except Exception as e:
        return f"Error processing question: {str(e)}"