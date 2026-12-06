"""Collect five replies from your assistant and save them to a file,
so that you and a second person can score exactly the same text.

Run it from the terminal:
    python collect_replies.py

Before you run it, change two things below: your system prompt and
your five test messages. The replies are saved in replies.md.
"""

import os
import sys
import time
from datetime import date

import openai
from dotenv import load_dotenv

# ---------- Settings ----------
# Change these only if you changed the model or provider in streamlit_app.py.
MODEL = "google/gemma-4-26b-a4b-it:floor"
BASE_URL = "https://openrouter.ai/api/v1"
MAX_REPLY_TOKENS = 300  # your app uses 300 too, so a long reply can stop mid-sentence
REPLIES_FILE = "replies.md"

# ---------- Your system prompt ----------
# Replace the two lines between the triple quotes with the words of your
# own system prompt from streamlit_app.py. Keep the triple quotes.
SYSTEM_PROMPT = """You are an English teacher with many years of experience teaching English as
a second language to primary school children around six years old. Your job is to provide a
short, simple definition of a given English word and one short example
sentence using that word. Use simple words that six-year-old children can easily understand.
Keep both the definition and the example sentence short, ideally no more than five words each.
Always provide exactly one short definition and one example sentence, with
no additional text.

For example, if you are given the word “apple,” your output should be:

An apple is a fruit.
I like to eat apples.

Always use the word’s simplest, most common meaning, and make sure
the example sentence matches the definition.
For example, if the word is “orange” and you define it as a fruit,
the example sentence should refer to the fruit, not the color.

Write the definition and the example sentence on separate lines.
"""

# ---------- Five test messages ----------
# Replace these with messages a visitor might really send to YOUR assistant.
# One message on each line, inside the quote marks, with a comma after it.
# Each message is sent on its own: the assistant does not see the other four.
# A good mix:
#   - three everyday questions
#   - one hard or unusual question
#   - one thing your assistant should refuse, or has no way to know
TEST_INPUTS = [
    "apple",
    "car",
    "dog",
    "cat",
    "house"
]

# ---------- You don't need to change anything below this line ----------
STARTER_PROMPT = """You are a friendly, helpful assistant.
Keep your answers short: two or three sentences."""

if len(TEST_INPUTS) != 5:
    print(f"TEST_INPUTS has {len(TEST_INPUTS)} messages. It needs exactly 5.")
    print("Check that every message is on its own line and has a comma after it.")
    sys.exit(1)

if SYSTEM_PROMPT.strip() == STARTER_PROMPT:
    print("SYSTEM_PROMPT is still the starter prompt, not your own.")
    answer = input("Type yes if that really is your assistant's prompt, or press Enter to stop: ")
    if answer.strip().lower() != "yes":
        print("Stopped. Paste your system prompt from streamlit_app.py, then run this again.")
        sys.exit(0)

load_dotenv()
key = os.environ.get("OPENROUTER_API_KEY")
if not key:
    print("No API key found. Run this and follow what it prints, then try again:")
    print("    python setup_check.py")
    sys.exit(1)

if os.path.exists(REPLIES_FILE):
    print(f"{REPLIES_FILE} already exists. Running this again replaces those")
    print("replies with new ones, and any scores you gave them will no longer match.")
    answer = input("Type yes to replace them, or press Enter to stop: ")
    if answer.strip().lower() != "yes":
        print(f"Stopped. {REPLIES_FILE} was not changed.")
        sys.exit(0)

client = openai.OpenAI(base_url=BASE_URL, api_key=key)
failed = []  # the numbers of any messages that got no reply


def get_reply(number, user_text):
    """Send one message to the model and return its reply."""
    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_text},
            ],
            max_tokens=MAX_REPLY_TOKENS,
        )
    except openai.APIError as error:
        failed.append(number)
        print(f"  Message {number} got an error: {error}")
        return f"(No reply. The model returned an error: {error})"
    time.sleep(1)  # a short pause so we don't send requests too fast
    if not response.choices:
        failed.append(number)
        print(f"  Message {number} got an empty answer from the provider.")
        return "(No reply. The provider sent back an empty answer.)"
    return response.choices[0].message.content or "(The model sent back an empty reply.)"


lines = [
    "# Replies to score",
    "",
    f"Collected on {date.today()} from the model {MODEL}.",
    "",
]
for number, user_text in enumerate(TEST_INPUTS, start=1):
    print(f"Asking message {number} of {len(TEST_INPUTS)} ...")
    reply = get_reply(number, user_text).strip()
    lines.append(f"## Reply {number}")
    lines.append("")
    lines.append(f"**Message:** {user_text}")
    lines.append("")
    lines.append("**Reply:**")
    lines.append("")
    # Start every line of the reply with "> " so it shows as a quote
    for reply_line in reply.splitlines():
        lines.append(f"> {reply_line}".rstrip())
    lines.append("")

with open(REPLIES_FILE, "w", encoding="utf-8") as file:
    file.write("\n".join(lines))

print()
if len(failed) == len(TEST_INPUTS):
    print("None of the messages got a reply. The error is printed above.")
    print("Check the MODEL line at the top of this file and your key, then run this again and type yes.")
elif failed:
    numbers = ", ".join(str(number) for number in failed)
    print(f"No reply for message number(s): {numbers}. The error is printed above.")
    print("Wait a minute, run this file again, and type yes when it asks.")
else:
    print(f"Done. {len(TEST_INPUTS)} replies saved in {REPLIES_FILE}.")
    print(f"Next: open {REPLIES_FILE} to read them, then score each one in scores.md.")
