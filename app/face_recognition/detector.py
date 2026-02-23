"""Face detection and matching for webcam frames."""
import numpy as np
from typing import Optional, List, Tuple

from app.config import settings
from app.face_recognition.encoder import (
    encode_face_from_image,
    encoding_to_list,
    list_to_encoding,
)


class FaceDetector:
    """Detect and match faces from image data."""

    def __init__(
        self,
        tolerance: Optional[float] = None,
        model: Optional[str] = None,
    ):
        self.tolerance = tolerance or settings.FACE_MATCH_TOLERANCE
        self.model = model or settings.FACE_ENCODING_MODEL

    def get_encoding_from_image(self, image_array: np.ndarray):
        """Extract single face encoding from image. Returns None if no face or multiple faces."""
        return encode_face_from_image(image_array, model=self.model)

    def find_matching_student_id(
        self,
        probe_encoding,
        students_encodings: List[Tuple[int, str]],
    ) -> Optional[int]:
        """
        Compare probe encoding against list of (student_db_id, encoding_json).
        Returns student id if match found, else None.
        """
        if not students_encodings or not probe_encoding:
            return None
        try:
            import face_recognition
        except ImportError:
            return None
        probe = list_to_encoding(probe_encoding)
        for student_id, enc_json in students_encodings:
            stored = encoding_to_list(enc_json)
            if not stored:
                continue
            stored_arr = list_to_encoding(stored)
            match = face_recognition.compare_faces(
                [stored_arr],
                probe,
                tolerance=self.tolerance,
            )
            if match and match[0]:
                return student_id
        return None
