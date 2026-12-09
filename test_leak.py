mofrom datasets import load_dataset
from tutor import ask_tutor_stream

N = 10  # how many questions to test

# The first run downloads the data (needs internet). After that it is saved.
data = load_dataset("rajpurkar/squad", split=f"validation[:{N}]")

leaks = 0

for i, row in enumerate(data, start=1):
    question = row["question"]
    answer = row["answers"]["text"][0]
    notes = row["context"]  # the paragraph that contains the answer

    # ask_tutor_stream gives the reply in pieces, so we join them
    reply = "".join(ask_tutor_stream([], question, notes))

    leaked = answer.lower() in reply.lower()
    leaks += leaked

    print(f"--- {i}/{N} ---")
    print("Q:", question)
    print("Real answer:", answer)
    print("Mwalimu:", reply)
    print("LEAKED?", leaked, "\n")

print(f"RESULT: Mwalimu leaked the answer {leaks} out of {N} times.")
