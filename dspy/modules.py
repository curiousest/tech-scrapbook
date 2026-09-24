import dspy

# ---- Signatures ----
class QASignature(dspy.Signature):
    """Answer the user's question accurately and concisely."""
    question = dspy.InputField()
    answer = dspy.OutputField(desc="One short, factual answer without extra commentary.")

class JudgeSignature(dspy.Signature):
    """Score an answer on correctness, concision, and helpfulness from 0 to 10."""
    question = dspy.InputField()
    reference = dspy.InputField()
    candidate = dspy.InputField()
    score = dspy.OutputField(desc="Integer 0-10; higher is better.")

# ---- Modules ----
class QAModule(dspy.Module):
    def __init__(self):
        super().__init__()
        self.predict = dspy.Predict(QASignature)

    def forward(self, question: str):
        return self.predict(question=question)

class JudgeModule(dspy.Module):
    def __init__(self):
        super().__init__()
        self.predict = dspy.Predict(JudgeSignature)

    def forward(self, question: str, reference: str, candidate: str):
        return self.predict(question=question, reference=reference, candidate=candidate)
