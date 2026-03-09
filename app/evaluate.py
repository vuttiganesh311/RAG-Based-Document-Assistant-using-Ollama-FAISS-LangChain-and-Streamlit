import pandas as pd
from ragas import evaluate
from ragas.metrics import faithfulness, answer_relevancy, context_precision, context_recall
from app.rag_chain import rag_answer

def evaluate_rag():
    df = pd.read_csv('./data/eval/eval_qa.csv')
    questions = df['question'].tolist()
    ground_truths = df.get('ground_truth', [None] * len(questions))
    reference_contexts = df.get('reference_context', [None] * len(questions))
    answers = []
    contexts = []
    for q in questions:
        result = rag_answer(q)
        answers.append(result['answer'])
        contexts.append(result['contexts'])
    dataset = {
        'question': questions,
        'answer': answers,
        'contexts': contexts,
        'ground_truth': ground_truths,
        'reference_context': reference_contexts
    }
    result = evaluate(dataset, metrics=[faithfulness, answer_relevancy, context_precision, context_recall])
    result.to_pandas().to_csv('./data/eval/report.csv', index=False)
    print(result)

if __name__ == "__main__":
    evaluate_rag()