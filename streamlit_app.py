import logging
import os

import numpy as np
import streamlit as st
from streamlit_image_comparison import image_comparison

from blob_images import create_container_client, decode_blob_image
from translations import get_text

logger = logging.getLogger(__name__)

AZURE_STORAGE_ACCOUNT_URL = os.environ.get("AZURE_STORAGE_ACCOUNT_URL", "").strip().rstrip("/")
AZURE_STORAGE_CONTAINER_NAME = os.environ.get("AZURE_STORAGE_CONTAINER_NAME", "").strip()

IMAGE_COMPARISONS = (
    ("southern_nebula", "hubble/southern_nebula_700.jpg", "webb/southern_nebula_700.jpg"),
    ("galaxy_cluster", "hubble/deep_field_700.jpg", "webb/deep_field_700.jpg"),
    ("carina_nebula", "hubble/carina_2800.png", "webb/carina_2800.jpg"),
    ("stephans_quintet", "hubble/stephans_quintet_2800.jpg", "webb/stephans_quintet_2800.jpg"),
)

# Initialize language in session state
if "language" not in st.session_state:
    st.session_state.language = "en"


def toggle_language():
    if st.session_state.language == "en":
        st.session_state.language = "fr"
    else:
        st.session_state.language = "en"


# Set page config with translated title
st.set_page_config(get_text("page_title", st.session_state.language), "🔭")


# Get translation function for current language
def t(key: str) -> str:
    return get_text(key, st.session_state.language)


if not AZURE_STORAGE_ACCOUNT_URL or not AZURE_STORAGE_CONTAINER_NAME:
    st.error(t("error_storage_config"))
    st.stop()


@st.cache_resource
def get_container_client(account_url: str, container_name: str):
    """Create a Blob container client backed by the current Azure identity."""
    return create_container_client(account_url, container_name)


@st.cache_data(ttl=3600, show_spinner=False)
def load_blob_image(account_url: str, container_name: str, blob_name: str) -> np.ndarray:
    """Download a blob using Azure RBAC and decode it into an RGB image."""
    container_client = get_container_client(account_url, container_name)
    return decode_blob_image(container_client, blob_name)


def render_comparison(title_key: str, hubble_blob: str, webb_blob: str) -> None:
    st.markdown(f"### {t(title_key)}")

    try:
        hubble_image = load_blob_image(
            AZURE_STORAGE_ACCOUNT_URL,
            AZURE_STORAGE_CONTAINER_NAME,
            hubble_blob,
        )
        webb_image = load_blob_image(
            AZURE_STORAGE_ACCOUNT_URL,
            AZURE_STORAGE_CONTAINER_NAME,
            webb_blob,
        )
        image_comparison(
            img1=hubble_image,
            img2=webb_image,
            label1=t("hubble"),
            label2=t("webb"),
        )
    except Exception:
        logger.exception(
            "Failed to load image comparison for blobs %s and %s",
            hubble_blob,
            webb_blob,
        )
        st.error(t("error_image_load"))


st.button(t("language"), on_click=toggle_language, type="primary")

st.header(t("header"))

st.write(t("intro_line1"))
st.write(t("intro_line2"))

for comparison in IMAGE_COMPARISONS:
    render_comparison(*comparison)
