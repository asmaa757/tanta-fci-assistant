import os, re, ast, json, time, html, base64
import streamlit as st
import chromadb
from dotenv import load_dotenv
from google import genai
from google.genai import errors

LOGO_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "logo.png")

st.set_page_config(page_title="Tanta FCI Assistant", page_icon=LOGO_PATH, layout="centered")

load_dotenv()
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

if not GOOGLE_API_KEY:
    st.error("GOOGLE_API_KEY not found in .env file")
    st.stop()

@st.cache_resource
def load_resources():
    scope = {
        "client": genai.Client(api_key=GOOGLE_API_KEY),
        "collection": chromadb.PersistentClient(path="./chroma_db").get_collection("tanta_fci_documents"),
        "errors": errors, "time": time,
    }
    # Take only the functions and constants from the notebook (nothing is run)
    for cell in json.load(open("Tanta_FCI_Assistant.ipynb", encoding="utf-8"))["cells"]:
        for node in ast.parse("".join(cell["source"])).body if cell["cell_type"] == "code" else []:
            if isinstance(node, ast.FunctionDef) or (isinstance(node, ast.Assign) and isinstance(node.value, (ast.Constant, ast.Dict))):
                exec(ast.unparse(node), scope)
    return scope

globals().update(load_resources())

SUGGESTION_ROWS = [
    [
        ("Faculty departments", "What are the faculty departments?"),
        ("Admission requirements", "What are the admission requirements?"),
        ("Credit hour system", "How does the credit hour system work?"),
    ],
    [
        ("Graduation requirements", "What are the graduation requirements?"),
        ("About the faculty", "Tell me about the faculty"),
    ],
]

with open(LOGO_PATH, "rb") as logo_file:
    LOGO_BASE64 = base64.b64encode(logo_file.read()).decode()

st.markdown("""
<style>
.stApp, [data-testid="stBottom"], [data-testid="stBottom"] > div { background-color: #ffffff; color: #0b1238; }
header[data-testid="stHeader"] { background: transparent; }
#MainMenu, footer { visibility: hidden; }
.block-container { padding-top: 3rem; }
[data-testid="stMainBlockContainer"], [data-testid="stBottomBlockContainer"] { max-width: 800px !important; width: 100% !important; margin-left: auto !important; margin-right: auto !important; padding-left: 1rem !important; padding-right: 1rem !important; }
.intro { text-align: center; margin: 4vh 0 45px; }
.intro-logo { display: block; width: 150px; height: auto; margin: 0 auto 14px; }
.intro-name { border-bottom: 3px solid #f2b705; display: table; margin: 0 auto; font-size: 32px; font-weight: 700; color: #103090; }
.intro-text { font-size: 19px; color: #545b75; max-width: 480px; margin: 10px auto 0; }
[data-testid="stChatInput"] { width: 100% !important; background: transparent; }
[data-testid="stChatInput"] > div { background-color: #ffffff !important; border: 1px solid #d8dff0 !important; border-radius: 999px !important; box-shadow: 0 1px 4px rgba(0,0,0,0.08); padding: 6px 10px; }
[data-testid="stChatInput"] div[data-baseweb="textarea"], [data-testid="stChatInput"] div[data-baseweb="base-input"] { background: transparent !important; border: none !important; }
[data-testid="stChatInput"] textarea { color: #0b1238 !important; caret-color: #0b1238; font-size: 20px !important; min-width: 0; }
[data-testid="stChatInput"] textarea::placeholder { color: #7a819b !important; }
[data-testid="stChatInput"] button { color: #777 !important; width: 42px !important; height: 42px !important; min-width: 42px !important; padding: 0 !important; border-radius: 50% !important; display: flex !important; align-items: center; justify-content: center; background: #e9edf6 !important; }
[data-testid="stChatInput"] button:not(:disabled) { background: #103090 !important; cursor: pointer; }
[data-testid="stChatInput"] button:not(:disabled), [data-testid="stChatInput"] button:not(:disabled) svg { color: white !important; fill: white !important; }
[class*="st-key-chips_"] { flex-direction: row !important; flex-wrap: wrap; justify-content: center; gap: 8px !important; }
[class*="st-key-chips_"] > div { width: auto !important; flex: 0 0 auto !important; }
[class*="st-key-chips_"] button { background: transparent; border: 1px solid #d3dbee; border-radius: 999px; color: #2b3563; padding: 9px 20px; min-height: 44px; }
[class*="st-key-chips_"] button p { font-size: 18px; }
[class*="st-key-chips_"] button:hover { border-color: #103090; color: #103090; background: transparent; }
.user-row { display: flex; justify-content: flex-end; padding: 8px 0 20px; }
.user-bubble { background: #103090; color: white; padding: 11px 20px; border-radius: 20px 20px 4px 20px; max-width: 75%; font-size: 20px; white-space: pre-wrap; overflow-wrap: anywhere; }
[class*="st-key-bot_"] { overflow-wrap: anywhere; background: #f2f5fc; padding: 10px 16px; border-radius: 16px 16px 16px 4px; width: fit-content !important; max-width: 85%; margin-bottom: 8px; }
[class*="st-key-bot_"] [data-testid="stMarkdownContainer"] { margin-bottom: 0; }
[class*="st-key-bot_"] p, [class*="st-key-bot_"] li { font-size: 20px; color: #0b1238; unicode-bidi: plaintext; text-align: start; }
[class*="st-key-bot_"] li { margin-bottom: 6px; }
[class*="st-key-bot_ar_"] { direction: rtl; }
[class*="st-key-bot_ar_"] ul, [class*="st-key-bot_ar_"] ol { padding-right: 1.4rem; padding-left: 0; }
.sources { direction: ltr; text-align: left; font-size: 13px; color: #7a819b; border-top: 1px solid #d8dff0; padding-top: 6px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
[class*="st-key-bot_"] table { display: block; overflow-x: auto; }
.typing { display: inline-block; background: #f2f5fc; color: #7a819b; padding: 8px 16px; border-radius: 16px 16px 16px 4px; font-size: 20px; margin-bottom: 20px; }
@media (max-width: 640px) {
[data-testid="stMainBlockContainer"], [data-testid="stBottomBlockContainer"] { padding-left: 0.75rem !important; padding-right: 0.75rem !important; }
.intro { margin: 1vh 0 28px; }
.intro-logo { width: 100px; }
.intro-name { font-size: 22px; }
.intro-text { font-size: 14px; }
[data-testid="stChatInput"] > div { padding: 3px 6px; }
[data-testid="stChatInput"] textarea { font-size: 16px !important; }
[data-testid="stChatInput"] textarea::placeholder { font-size: 14px; }
[data-testid="stChatInput"] button { width: 34px !important; height: 34px !important; min-width: 34px !important; }
[class*="st-key-chips_"] { flex-direction: column !important; align-items: center; gap: 6px !important; }
[class*="st-key-chips_"] > div { width: 70% !important; }
[class*="st-key-chips_"] button { width: 100% !important; }
[class*="st-key-chips_"] button { padding: 6px 14px; min-height: 38px; }
[class*="st-key-chips_"] button p, [class*="st-key-chips_"] button div { font-size: 13px !important; }
.user-bubble { font-size: 14px; padding: 8px 14px; max-width: 88%; }
[class*="st-key-bot_"] { max-width: 100%; padding: 8px 12px; }
[class*="st-key-bot_"] p, [class*="st-key-bot_"] li { font-size: 14px !important; }
.typing { font-size: 14px; }
.sources { font-size: 11px; }
}
</style>
""", unsafe_allow_html=True)

def get_answer(question):
    retrieved = retrieve(embed([question])[0])
    context = "\n\n".join(f"Source: {item['source']}, Page: {item['page']}\nContent: {item['text']}" for item in retrieved)

    prompt = f"""
You are Tanta FCI Assistant, a helpful university assistant.

Answer the question using ONLY the information in the provided context.
If the answer is not available in the context, clearly say:
"{NOT_FOUND}"

Always answer in the same language as the question, even if the context is
written in another language. If the question is in English, translate the
information from the context and answer fully in English. If the question is
in Arabic, answer in Arabic. This also applies to the "couldn't find" sentence.

Format the answer in clear Markdown:
- Start with a short introduction sentence.
- When there are several items or steps, put each one on its own line as a
  numbered or bulleted Markdown list. Never write 1, 2, 3, 4 inside one paragraph.
- Keep paragraphs short and leave a blank line between sections.

Always write the sources in English, even when the answer is in Arabic.
Put them at the end, after a blank line, in exactly this format:

**Sources:**
Source: <filename>, Page: <page number>

Write each source on its own line, without bullets or numbers.

Keep source filenames exactly as they are. Do not translate the words
"Sources", "Source" or "Page", and use English digits for page numbers.
Do not make up information.

Context:
{context}

Question:
{question}
"""

    response = client.models.generate_content(model=GENERATION_MODEL, contents=prompt)
    return response.text or "No answer was generated. Please try again."

def split_sources(answer):
    heading = list(re.finditer(r"\**Sources\s*:\**", answer))
    if not heading:
        return answer, ""
    section = answer[heading[-1].end():]
    found = re.findall(r"Source:\s*(.+?),\s*Page:\s*(\d+)", section)
    if not found:
        return answer, ""

    files = {}
    for name, page in found:
        name = re.sub(r"\.(pdf|docx?|txt)$", "", name.strip(" *`"), flags=re.I)
        pages = files.setdefault(name, [])
        if page not in pages:
            pages.append(page)

    line = " • ".join(f"{name} (p. {', '.join(pages)})" for name, pages in files.items())
    return answer[:heading[-1].start()].rstrip(), f"Source: {line}"

def error_message(error):
    if getattr(error, "code", None) == 429:
        if "perday" in str(error).lower():
            return "Sorry, you've reached today's limit. Please try again tomorrow."
        return "Too many requests right now. Please wait a minute and try again."
    print(f"Error: {error}")
    return "Sorry, something went wrong. Please try again."

def send_question(question):
    question = (question or "").strip()
    if question:
        st.session_state.messages.append({"role": "user", "content": question})
        st.session_state.selected = None

def choose_suggestion(question):
    st.session_state["home_input"] = question
    st.session_state.selected = question

def send_from_input(key):
    send_question(st.session_state[key])

if "messages" not in st.session_state:
    st.session_state.messages = []

if not st.session_state.messages:
    with st.container(key="welcome"):
        st.markdown(
            f'''
            <div class="intro">
                <img class="intro-logo" src="data:image/png;base64,{LOGO_BASE64}" alt="Faculty logo">
                <div class="intro-name">Tanta FCI Assistant</div>
                <div class="intro-text">Your AI-powered assistant for the Faculty of
                Computers and Informatics, Tanta University.</div>
            </div>
            ''',
            unsafe_allow_html=True
        )

        with st.container():
            st.chat_input(
                "Message Tanta FCI Assistant...",
                key="home_input",
                on_submit=send_from_input,
                args=("home_input",)
            )

        for row_number, row in enumerate(SUGGESTION_ROWS):
            with st.container(key=f"chips_{row_number}"):
                for number, (label, question) in enumerate(row):
                    key = f"chip_{row_number}_{number}"
                    st.button(label, key=key, on_click=choose_suggestion, args=(question,))

                    if st.session_state.get("selected") == question:
                        selected_key = key

        if st.session_state.get("selected"):
            st.markdown(
                f"""<style>
                .st-key-{selected_key} button {{
                    background: #fff4cc !important;
                    border: 2px solid #f2b705 !important;
                    color: #103090 !important;
                }}
                </style>""",
                unsafe_allow_html=True
            )

else:
    st.markdown("<style>.st-key-welcome { display: none !important; }</style>", unsafe_allow_html=True)

    for i, message in enumerate(st.session_state.messages):
        if message["role"] == "user":
            st.markdown(f'<div class="user-row"><div class="user-bubble" dir="auto">{html.escape(message["content"])}</div></div>', unsafe_allow_html=True)
        else:
            is_arabic = re.search(r"[\u0600-\u06FF]", message["content"])
            with st.container(key=f"bot_ar_{i}" if is_arabic else f"bot_{i}"):
                text, sources = split_sources(message["content"])
                st.markdown(text)
                if sources:
                    safe = html.escape(sources)
                    st.markdown(f'<div class="sources" title="{safe}">{safe}</div>', unsafe_allow_html=True)

    waiting = st.session_state.messages[-1]["role"] == "user"

    st.chat_input(
        "Message Tanta FCI Assistant...",
        key="chat_input",
        on_submit=send_from_input,
        args=("chat_input",),
        disabled=waiting
    )

    if waiting:
        typing = st.empty()
        typing.markdown('<div class="typing">Typing...</div>', unsafe_allow_html=True)

        try:
            answer = get_answer(st.session_state.messages[-1]["content"])
        except Exception as error:
            answer = error_message(error)

        st.session_state.messages.append({"role": "assistant", "content": answer})
        st.rerun()


# streamlit run app.py