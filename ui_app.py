# ui_app.py

import streamlit as st
import requests

st.set_page_config(page_title="Durango Repair Assistant", layout="wide")

st.sidebar.title("🛠️ Durango AI Agent")
st.sidebar.info("Ask about repair manuals. Answers are based only on loaded documents.")

st.title("🧠 Ask Your Repair Assistant")

question = st.text_input("What do you want to know?", placeholder="e.g., what oil should I use?")

if st.button("Ask") and question.strip():
    with st.spinner("Asking the AI..."):
        try:
            response = requests.post("http://localhost:8000/ask", json={"question": question})
            response.raise_for_status()  # Raise error for 4xx/5xx
            data = response.json()

            # Show answer cleanly
            st.markdown("### 💡 Answer", unsafe_allow_html=True)
            st.markdown(data.get("answer", "_No answer returned._"), unsafe_allow_html=True)

            # Expandable context panel
            for i, chunk in enumerate(data["matched_context"], 1):
                header, *rest = chunk.split("\n", 1)
                body = rest[0] if rest else ""

                if "🖼️" in header:
                    st.markdown(f"---\n**📷 Chunk {i} (image-heavy):**\n\n{header}\n\n{body}", unsafe_allow_html=True)
                else:
                    st.markdown(f"---\n**Chunk {i}:**\n\n{header}\n\n{body}", unsafe_allow_html=True)


        except requests.exceptions.RequestException as e:
            st.error(f"❌ Request error: {e}")
            st.stop()
        except ValueError as e:
            st.error(f"❌ Could not parse JSON from backend: {e}")
            st.text(f"Raw response:\n{response.text}")
            st.stop()
            st.markdown(f"### 💡 Answer:\n\n{data['answer']}", unsafe_allow_html=True)

            with st.expander("📚 Context (from documents)"):
                for i, chunk in enumerate(data["matched_context"], 1):
                    st.markdown(f"---\n**Chunk {i}:**\n{chunk}", unsafe_allow_html=True)

        except Exception as e:
            st.error(f"❌ Could not reach backend: {e}")
else:
    st.markdown("ℹ️ Type a question and click *Ask* to get started.")
