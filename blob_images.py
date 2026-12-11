"""Azure Blob Storage access and image decoding helpers."""

import cv2
import numpy as np
from azure.identity import DefaultAzureCredential
from azure.storage.blob import BlobServiceClient


def create_container_client(account_url: str, container_name: str):
    """Create a container client using the best credential for the environment."""
    credential = DefaultAzureCredential()
    service_client = BlobServiceClient(account_url=account_url, credential=credential)
    return service_client.get_container_client(container_name)


def decode_blob_image(container_client, blob_name: str) -> np.ndarray:
    """Download an image blob and decode it into RGB pixel data."""
    image_bytes = container_client.download_blob(blob_name).readall()
    encoded_image = np.frombuffer(image_bytes, dtype=np.uint8)
    decoded_image = cv2.imdecode(encoded_image, cv2.IMREAD_COLOR)

    if decoded_image is None:
        raise ValueError(f"Blob is not a supported image: {blob_name}")

    return cv2.cvtColor(decoded_image, cv2.COLOR_BGR2RGB)
