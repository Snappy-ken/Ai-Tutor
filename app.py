import streamlit as st
from tutor import ask_tutor_stream, MODEL
from notes import read_file, split_into_chunks, find_relevant

st.set_page_config(page_title="Mwalimu", page_icon="🎓", layout="centered")

# Custom CSS (the look)
st.markdown(
    """
    <style>
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}

    h1 {
        background: linear-gradient(90deg, #F5B82E, #1B9E5A);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 800;
    }

    [data-testid="stChatMessage"] {
        border-radius: 16px;
        padding: 0.9rem 1rem;
        margin-bottom: 0.6rem;
        background-color: rgba(255, 255, 255, 0.04);
    }

    div.stButton > button {
        width: 100%;
        border-radius: 12px;
        border: 1px solid rgba(245, 184, 46, 0.5);
    }
    </style>
    """,
    unsafe_allow_html=True,
)

USER_AVATAR = "🧑‍🎓"
TUTOR_AVATAR = "🎓"

STARTERS = [
    "Help me understand recursion",
    "Help me with my Python homework",
    "Help me understand my notes",
]

if "history" not in st.session_state:
    st.session_state.history = []

# Sidebar
with st.sidebar:
    st.header("🎓 Mwalimu")
    st.caption(f"Running offline on your laptop 🔒\n\nModel: {MODEL}")

    if st.button("➕ New chat"):
        st.session_state.history = []

    st.divider()
    uploaded = st.file_uploader(
        "Upload your notes",
        type=["pdf", "docx", "pptx"],
        help="PDF, Word, or PowerPoint",
    )
    if uploaded and st.session_state.get("file_name") != uploaded.name:
        text = read_file(uploaded)
        st.session_state.chunks = split_into_chunks(text)
        st.session_state.file_name = uploaded.name
        if not text.strip():
            st.warning("I found no text. Is it scanned or all pictures?")

    if st.session_state.get("chunks"):
        st.success(f"Notes loaded: {len(st.session_state.chunks)} pieces")

# Title
st.title("Mwalimu")
st.caption("Your teacher who helps you think, not just copy answers.")

# Show old messages
for msg in st.session_state.history:
    avatar = USER_AVATAR if msg["role"] == "user" else TUTOR_AVATAR
    with st.chat_message(msg["role"], avatar=avatar):
        st.write(msg["content"])

# Chat box
prompt = st.chat_input("Ask Mwalimu...")

# Welcome screen with starter buttons (only for an empty chat)
welcome = st.empty()
if not st.session_state.history and not prompt:
    with welcome.container():
        st.markdown("### Karibu! 👋")
        st.write("I am Mwalimu. I will not hand you answers, but I will help you find them. Pick one to start, or type below:")
        cols = st.columns(3)
        for col, text in zip(cols, STARTERS):
            if col.button(text):
                prompt = text

# Handle a new message
if prompt:
    welcome.empty()  # remove the welcome screen

    with st.chat_message("user", avatar=USER_AVATAR):
        st.write(prompt)

    chunks = st.session_state.get("chunks", [])
    notes = "\n\n".join(find_relevant(chunks, prompt))

    with st.chat_message("assistant", avatar=TUTOR_AVATAR):
        st.write_stream(ask_tutor_stream(st.session_state.history, prompt, notes))
