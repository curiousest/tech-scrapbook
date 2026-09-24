import random
import dspy
from modules import QAModule, JudgeModule, QASignature
from data import QA_TRAIN, QA_VALID

# 1) Configure a base LM (swap for your provider)
#    Example: dspy.OpenAI(api_key=..., model="gpt-4o-mini")
lm = dspy.OpenAI(model="gpt-4o-mini")  # or "gpt-4o", "gpt-4.1-mini", etc.
dspy.settings.configure(lm=lm)

# 2) Instantiate modules
qa = QAModule()
judge = JudgeModule()

# 3) Utility: compute average judge score over a dataset
def eval_avg_score(pairs):
    scores = []
    for q, ref in pairs:
        cand = qa(question=q).answer
        s = judge(question=q, reference=ref, candidate=cand).score
        try:
            s_int = int(str(s).strip())
        except:
            s_int = 0
        scores.append(s_int)
    return sum(scores) / max(1, len(scores))

# Baseline
baseline = eval_avg_score(QA_VALID)
print(f"[Baseline] Avg judge score on VALID: {baseline:.2f}")

# 4) Build an ExampleSet for DSPy optimization
examples = []
for q, ref in QA_TRAIN:
    # We’ll store the *goal behavior* as a mapping: question -> reference
    examples.append(dspy.Example(question=q, answer=ref).with_inputs("question"))

trainset = dspy.ExampleSet(examples)

# 5) Choose a teleprompter (optimizer) and compile an improved QA
#    BootstrapFewShotWithRandomSearch is a good starter; feel free to try MIPROv2.
from dspy.teleprompt import BootstrapFewShotWithRandomSearch

teleprompter = BootstrapFewShotWithRandomSearch(
    metric=lambda gold, pred, trace=None:  # metric to maximize on TRAIN
        _judge_pair(judge, gold["question"], gold["answer"], pred["answer"]),
    max_bootstrapped_demos=6,
    num_trials=12,
)

def _judge_pair(judge, q, ref, cand):
    s = judge(question=q, reference=ref, candidate=cand).score
    try:
        return int(str(s).strip())
    except:
        return 0

# Compile an *optimized* QA module
optimized_qa = teleprompter.compile(QASignature, trainset=trainset)

# Swap the old qa for the optimized one
qa = optimized_qa

# 6) Evaluate again
improved = eval_avg_score(QA_VALID)
print(f"[After Optimize] Avg judge score on VALID: {improved:.2f}")
