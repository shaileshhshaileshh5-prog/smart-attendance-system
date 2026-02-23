from deepface import DeepFace
import numpy as np

def encode_face(image_path):
    """
    Returns face embedding from image
    """
    embedding = DeepFace.represent(
        img_path=image_path,
        model_name="Facenet",
        enforce_detection=False
    )
    return np.array(embedding[0]["embedding"])