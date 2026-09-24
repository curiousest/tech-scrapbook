import dspy
from modules import QAModule, JudgeModule
from data import QA_VALID

# Re-configure LM the same way as in train.py (or load saved artifacts if you serialize prompts)
lm = dspy.OpenAI(model="gpt-4o-mini")
dspy.settings.configure(lm=lm)

qa = QAModule()
judge = JudgeModule()

print("Question | Candidate | Score")
print("-"*60)
for q, ref in QA_VALID:
    cand = qa(question=q).answer
    s = judge(question=q, reference=ref, candidate=cand).score
    print(f"{q} | {cand} | {s}")
