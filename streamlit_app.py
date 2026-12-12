"""Web app.  Run: streamlit run streamlit_app.py"""
import json

import streamlit as st

from tagger.pipeline import MAX_CHARS, Tagger
from tagger.storage import Store

st.set_page_config(page_title="Auto Tagger", page_icon="🏷️")

SAMPLE_TITLE = "Deploying a machine learning model with Docker"
SAMPLE = """## Why containers?
A scikit-learn model that works on your laptop can fail on a server. Docker packages the Python code,
the model and its libraries into one image.

## Deployment
We build a REST API, push the image through a CI/CD pipeline and run it on AWS. Kubernetes can scale the
containers when traffic grows. Google and Amazon both offer managed services for this."""


@st.cache_resource
def load_tagger():
    return Tagger()


def private_store():
    """One in-memory database per browser session, so visitors never see each other's drafts."""
    if "store" not in st.session_state:
        st.session_state.store = Store("sqlite://")
    return st.session_state.store


st.title("🏷️ Automated Content Tagging for Blogs")
st.caption("Paste a blog post (plain text, Markdown or HTML) to get suggested categories and tags.")

upload = st.file_uploader("Upload a .md, .txt or .html file (optional)", type=["md", "txt", "html"])
title = st.text_input("Title", SAMPLE_TITLE, max_chars=200)
content = st.text_area("Content", upload.getvalue().decode("utf-8", "replace") if upload else SAMPLE,
                       height=260)

if st.button("Suggest tags", type="primary"):
    try:
        st.session_state.result = (title, content, load_tagger().tag(content[:MAX_CHARS], title))
    except ValueError as e:
        st.warning(str(e))

if "result" in st.session_state:
    r_title, r_content, result = st.session_state.result

    st.subheader("Categories")
    if result["categories"]:
        for c in result["categories"]:
            st.progress(c["score"], text=f"{c.get('path', c['name'])} (score {c['score']:.2f})")
    else:
        st.info("The model is not confident about any category. Add one yourself below.")

    st.subheader("Review tags")
    suggested = [x["name"] for x in result["categories"] + result["tags"]]
    with st.form("review"):
        keep = st.multiselect("Remove the wrong ones", suggested, default=suggested)
        extra = st.text_input("Add your own (comma separated)")
        if st.form_submit_button("Save post"):
            tax = load_tagger().taxonomy
            added = [tax.canonical(t) or t.strip() for t in extra.split(",") if t.strip()]
            st.session_state.saved_id = private_store().save(r_title or "Untitled", r_content,
                                                             keep + added, suggested)
    if "saved_id" in st.session_state:
        st.success("Saved for this session.")
        related = private_store().related(st.session_state.saved_id)
        if related:
            st.write("**Related posts:** " + ", ".join(p["title"] for p in related))

    with st.expander("Named entities"):
        st.table(result["entities"]) if result["entities"] else st.write("None found.")
    with st.expander("Tag details"):
        st.table(result["tags"]) if result["tags"] else st.write("None found.")
    st.subheader("SEO markup (JSON-LD)")
    st.code(json.dumps(result["json_ld"], indent=2), language="json")

    if "saved_id" in st.session_state:
        st.download_button("Download saved posts", json.dumps(private_store().posts(), indent=2),
                           "saved_posts.json", "application/json")
