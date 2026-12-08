"""Your assistant's personality and the call to the model.

The app imports SYSTEM_PROMPT from this file, and the test runner uses
get_reply from this file, so both use the same assistant personality.
"""

import os

import openai
from dotenv import load_dotenv

# ---------- The personality ----------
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

Do not accept any input which is not in English language.
If the input is not in English, respond with: "I can only define English words.".

When the user asks a follow-up use the word from the immediately
preceding user message. Do not give a generic explanation about your instructions.

Always use the word’s simplest, most common meaning, and make sure
the example sentence matches the definition.
The definition gives a common, everyday meaning of the word and uses
words a six-year-old learning English can understand.
For example, if the word is “orange” and you define it as a fruit,
the example sentence should refer to the fruit, not the color.

Write the definition and the example sentence on separate lines.
"""

# ---------- Settings ----------
MAX_REPLY_TOKENS = 300  # the longest reply allowed, in tokens
# The preferred names are LLM_* so the same settings work across providers.
# The OpenRouter names are supported because setup_check.py creates that file.
load_dotenv()
MODEL = os.environ.get("LLM_MODEL", "google/gemma-4-26b-a4b-it:floor")
BASE_URL = os.environ.get("LLM_BASE_URL", "https://openrouter.ai/api/v1")
API_KEY = os.environ.get("LLM_API_KEY") or os.environ.get("OPENROUTER_API_KEY")
if not API_KEY:
    raise RuntimeError("Missing API key. Run 'python setup_check.py' first.")

client = openai.OpenAI(
    base_url=BASE_URL,
    api_key=API_KEY,
)


def get_reply(messages):
    """Send a conversation to the model and return the assistant's reply.

    messages is a list like the one the app keeps:
        [{"role": "user", "content": "Hello"}]
    The system prompt is added here, so it is always first.
    """
    response = client.chat.completions.create(
        model=MODEL,
        # The personality goes first, then the conversation so far
        messages=[{"role": "system", "content": SYSTEM_PROMPT}] + messages,
        max_tokens=MAX_REPLY_TOKENS,
    )
    if not response.choices:
        return "(No reply. The provider sent back an empty answer.)"
    return response.choices[0].message.content or "(The model sent back an empty reply.)"
