import os
import streamlit as st
from dotenv import load_dotenv

# ── Page config (must be first Streamlit call) ───────────────────────────────
st.set_page_config(
    page_title="Air India AI Assistant",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Load secrets (.env locally, st.secrets on Streamlit Cloud) ───────────────
load_dotenv()

try:
    for secret_key in ("AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY", "AWS_SESSION_TOKEN", "AWS_DEFAULT_REGION"):
        if secret_key in st.secrets:
            os.environ[secret_key] = str(st.secrets[secret_key])
except Exception:
    pass

os.environ.setdefault("AWS_DEFAULT_REGION", "eu-west-3")

@st.cache_resource
def load_rag():
    from main import get_response, vector_store
    return get_response, vector_store

get_response, vector_store = load_rag()

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
/* ── Google Font ── */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

/* ── Global ── */
html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

/* ── Hide default Streamlit chrome ── */
#MainMenu, footer, header { visibility: hidden; }

/* ── App background ── */
.stApp {
    background: hsl(225, 25%, 96%);
}

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: hsl(225, 55%, 12%) !important;
    border-right: 1px solid hsla(43, 90%, 50%, 0.15);
}
[data-testid="stSidebar"] * { color: white !important; }
[data-testid="stSidebar"] h1 {
    color: hsl(43, 95%, 62%) !important;
    font-size: 1.1rem !important;
    font-weight: 700 !important;
    letter-spacing: 0.02em;
}
[data-testid="stSidebar"] p, [data-testid="stSidebar"] li {
    color: hsla(0,0%,100%,0.7) !important;
    font-size: 0.83rem !important;
    line-height: 1.7 !important;
}
[data-testid="stSidebar"] hr {
    border-color: hsla(43, 90%, 50%, 0.2) !important;
    margin: 14px 0 !important;
}

/* ── Chat input ── */
[data-testid="stChatInput"] textarea {
    background: white !important;
    border: 1.5px solid hsl(225, 20%, 85%) !important;
    border-radius: 14px !important;
    font-family: 'Inter', sans-serif !important;
    font-size: 0.92rem !important;
    color: hsl(225, 60%, 10%) !important;
    padding: 12px 18px !important;
}
[data-testid="stChatInput"] textarea:focus {
    border-color: hsl(225, 45%, 30%) !important;
    box-shadow: 0 0 0 3px hsla(225, 45%, 30%, 0.12) !important;
}

/* ── Chat messages ── */
[data-testid="stChatMessage"] {
    background: white !important;
    border-radius: 16px !important;
    border: 1px solid hsl(225, 20%, 90%) !important;
    box-shadow: 0 2px 8px hsla(225, 60%, 8%, 0.06) !important;
    padding: 4px 8px !important;
    margin-bottom: 8px !important;
}

/* User bubble */
[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) {
    background: hsl(225, 55%, 14%) !important;
    border-color: hsl(225, 45%, 20%) !important;
}
[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) p {
    color: white !important;
}

/* ── Spinner ── */
[data-testid="stSpinner"] { color: hsl(43, 90%, 50%) !important; }

/* ── Source expander ── */
[data-testid="stExpander"] {
    background: hsl(225, 20%, 97%) !important;
    border: 1px solid hsl(225, 20%, 90%) !important;
    border-radius: 10px !important;
    margin-top: 6px !important;
}
[data-testid="stExpander"] summary {
    font-size: 0.78rem !important;
    font-weight: 600 !important;
    color: hsl(225, 30%, 40%) !important;
    letter-spacing: 0.04em !important;
    text-transform: uppercase !important;
}

/* ── New chat button ── */
div[data-testid="stButton"] > button {
    background: hsla(43, 90%, 50%, 0.12) !important;
    color: hsl(43, 95%, 62%) !important;
    border: 1px solid hsla(43, 90%, 50%, 0.3) !important;
    border-radius: 8px !important;
    font-size: 0.83rem !important;
    font-weight: 500 !important;
    transition: all 0.2s ease !important;
    width: 100% !important;
}
div[data-testid="stButton"] > button:hover {
    background: hsla(43, 90%, 50%, 0.22) !important;
    border-color: hsla(43, 90%, 50%, 0.5) !important;
}
</style>
""", unsafe_allow_html=True)


# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## ✈️ Air India\n### AI Assistant")
    st.markdown("---")

    if st.button("＋  New Conversation"):
        st.session_state.messages = []
        st.rerun()

    st.markdown("---")
    st.markdown("**About**")
    st.markdown(
        "Ask anything about Air India — baggage policies, routes, check-in, "
        "loyalty programmes, and more.\n\n"
        "Answers are grounded in official Air India documents."
    )
    st.markdown("---")
    st.markdown("**Documents indexed**")
    st.markdown(
        "- Domestic Routes Feb 2025\n"
        "- International Routes Feb 2025\n"
        "- Air India Fact Sheet\n"
        "- AIESL Employee Regulations\n"
        "- Air India History"
    )
    st.markdown("---")
    st.caption("Powered by Amazon Nova Pro · ChromaDB")
    if not (os.environ.get("AWS_ACCESS_KEY_ID") and os.environ.get("AWS_SECRET_ACCESS_KEY")):
        st.warning("AWS credentials not configured. Add `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY` in Streamlit Secrets.")


# ── Page header ───────────────────────────────────────────────────────────────
st.markdown("""
<div style="padding: 24px 0 16px; display:flex; align-items:center; gap:14px;">
  <div style="background:linear-gradient(135deg,hsl(225,55%,12%),hsl(225,45%,22%));
              width:52px;height:52px;border-radius:14px;display:flex;
              align-items:center;justify-content:center;font-size:26px;
              box-shadow:0 4px 14px hsla(225,60%,8%,0.25);">✈️</div>
  <div>
    <h2 style="margin:0;font-size:1.35rem;font-weight:700;
               color:hsl(225,60%,10%);line-height:1.2;">
      Air India Knowledge Assistant
    </h2>
    <p style="margin:0;font-size:0.82rem;color:hsl(225,15%,50%);">
      Retrieval-Augmented Generation · Amazon Nova Pro
    </p>
  </div>
</div>
""", unsafe_allow_html=True)


# ── Session state ─────────────────────────────────────────────────────────────
if "messages" not in st.session_state:
    st.session_state.messages = []


# ── Empty state ───────────────────────────────────────────────────────────────
if not st.session_state.messages and not st.session_state.get("pending_prompt"):
    st.markdown("""
    <div style="text-align:center;padding:32px 0 28px;">
      <p style="font-size:0.92rem;color:hsl(225,15%,50%);max-width:480px;margin:0 auto 24px;line-height:1.75;">
        Ask me anything about Air India. I retrieve relevant passages from
        official documents before answering.
      </p>
    </div>
    """, unsafe_allow_html=True)

    # Suggestion chips via columns
    chips = [
        ("🧳", "Baggage allowance rules for domestic flights?"),
        ("📲", "How do I check in online?"),
        ("🌟", "What is the Flying Returns programme?"),
        ("🍽️", "What meals are served on international flights?"),
        ("↩️", "What is the cancellation & refund policy?"),
        ("💺", "Tell me about Air India's business class."),
    ]
    cols = st.columns(3)
    for i, (icon, q) in enumerate(chips):
        with cols[i % 3]:
            if st.button(f"{icon}  {q}", key=f"chip_{i}"):
                st.session_state.pending_prompt = q
                st.rerun()


def render_sources(sources):
    if not sources:
        return
    with st.expander(f"📚  {len(sources)} source(s) retrieved"):
        for src in sources:
            label = os.path.basename(src.get("source", "Air India Document"))
            page = src.get("page")
            if page is not None:
                label += f"  ·  Page {int(page) + 1}"
            st.markdown(f"**{label}**")
            st.caption(src["content"][:280] + "…")
            st.divider()


# ── Render history ────────────────────────────────────────────────────────────
for msg in st.session_state.messages:
    with st.chat_message(msg["role"], avatar="✈️" if msg["role"] == "assistant" else "👤"):
        st.markdown(msg["content"])
        render_sources(msg.get("sources"))


# ── Chat input ────────────────────────────────────────────────────────────────
chat_input_prompt = st.chat_input("Ask anything about Air India…")
pending_prompt = st.session_state.pop("pending_prompt", None)
if question := (pending_prompt or chat_input_prompt):
    # Append & show user message
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user", avatar="👤"):
        st.markdown(question)

    # Fetch answer
    with st.chat_message("assistant", avatar="✈️"):
        with st.spinner("Searching documents and generating answer…"):
            try:
                # Retrieve sources once and pass into get_response
                docs = vector_store.similarity_search(question, k=3)
                sources = [
                    {
                        "content": doc.page_content[:300],
                        "page":    doc.metadata.get("page"),
                        "source":  doc.metadata.get("source", "Air India Document"),
                    }
                    for doc in docs
                ]

                # Get LLM answer
                result = get_response(question, docs=docs)
                answer = result["output"]["message"]["content"][0]["text"]

                st.markdown(answer)
                render_sources(sources)

                st.session_state.messages.append({
                    "role":    "assistant",
                    "content": answer,
                    "sources": sources,
                })

            except Exception as e:
                err = f"⚠️ Error: {e}"
                st.error(err)
                st.session_state.messages.append({
                    "role":    "assistant",
                    "content": err,
                    "sources": [],
                })
