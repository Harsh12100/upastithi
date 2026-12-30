import json
import dlib
import numpy as np
import face_recognition_models
from sklearn.svm import SVC
import streamlit as st

from src.database.db import get_all_students

FACE_MATCH_THRESHOLD = 0.6
MIN_FACE_WIDTH_RATIO = 0.18
MIN_FACE_HEIGHT_RATIO = 0.20
FRAME_EDGE_MARGIN_RATIO = 0.025
MIN_HEAD_TURN_DELTA = 0.035


@st.cache_resource
def load_dlib_models():
    detector = dlib.get_frontal_face_detector() 


    sp = dlib.shape_predictor(
        face_recognition_models.pose_predictor_model_location()
    )

    facerec = dlib.face_recognition_model_v1(
        face_recognition_models.face_recognition_model_location()
    )

    return detector, sp, facerec

def get_face_embeddings(image_np):
    return [observation["embedding"] for observation in get_face_observations(image_np)]


def get_face_observations(image_np):
    """Return face embeddings and landmark-based, mirror-independent yaw estimates."""
    detector, sp, facerec = load_dlib_models()
    faces = detector(image_np, 1)
    image_height, image_width = image_np.shape[:2]
    observations = []

    for face in faces:
        shape = sp(image_np, face)
        face_descriptor = facerec.compute_face_descriptor(image_np, shape, 1) #128 embedding
        points = np.asarray([(shape.part(i).x, shape.part(i).y) for i in range(68)], dtype=np.float32)
        left_x, right_x = float(points[0, 0]), float(points[16, 0])
        face_width = max(right_x - left_x, 1.0)
        nose_position = (float(points[30, 0]) - left_x) / face_width
        yaw = nose_position - 0.5

        box_left = max(0, face.left())
        box_top = max(0, face.top())
        box_right = min(image_width, face.right())
        box_bottom = min(image_height, face.bottom())
        box_width = max(0, box_right - box_left)
        box_height = max(0, box_bottom - box_top)
        center_x = (box_left + box_right) / (2 * image_width)
        center_y = (box_top + box_bottom) / (2 * image_height)
        margin_x = FRAME_EDGE_MARGIN_RATIO * image_width
        margin_y = FRAME_EDGE_MARGIN_RATIO * image_height

        framing_error = None
        if (face.left() < margin_x or face.top() < margin_y
                or face.right() > image_width - margin_x or face.bottom() > image_height - margin_y):
            framing_error = "Your face is too close to the edge. Move back and center your whole face in the oval."
        elif box_width / image_width < MIN_FACE_WIDTH_RATIO or box_height / image_height < MIN_FACE_HEIGHT_RATIO:
            framing_error = "Your face is too far away. Move closer until your face fills more of the oval."
        elif not (0.22 <= center_x <= 0.78 and 0.18 <= center_y <= 0.82):
            framing_error = "Your face is off-center. Look straight at the camera and center your face in the oval."

        observations.append({
            "embedding": np.asarray(face_descriptor, dtype=np.float64),
            "yaw": float(yaw),
            "framing_error": framing_error,
        })
    return observations

@st.cache_resource(show_spinner=False)
def get_trained_model():
    X = []
    y = []


    student_db = get_all_students()

    if not student_db:
        return None
    
    for student in student_db:
        embedding = student.get('face_embedding')
        if embedding:
            if isinstance(embedding, str):
                embedding = json.loads(embedding)  # convert string to list
            
            X.append(np.array(embedding, dtype=np.float64))
            y.append(student.get('id'))

    if len(X) ==0:
        return 0
    
    clf = SVC(kernel='linear', probability=True, class_weight='balanced')

    try:
        clf.fit(X, y)
    except ValueError:
        pass

    return {'clf': clf, 'X':X, "y":y}


def train_classifier():
    st.cache_resource.clear()
    model_data = get_trained_model()
    return bool(model_data)

def predict_attendance(class_image_np, encodings=None):
    if encodings is None:
        encodings = get_face_embeddings(class_image_np)
    detected_student = {}

    # Reject empty or multi-face captures before querying Supabase or matching.
    if len(encodings) != 1:
        return detected_student, [], len(encodings)

    model_data = get_trained_model()

    if not model_data:
        return detected_student, [], len(encodings)
    
    clf = model_data['clf']
    X_train = model_data['X']
    y_train = model_data['y']

    all_students = sorted(list(set(y_train)))
    encoding = encodings[0]
    predicted_id = clf.predict([encoding])[0] if len(all_students) >= 2 else all_students[0]

    student_samples = [sample for sample, label in zip(X_train, y_train) if label == predicted_id]
    best_match_score = min(np.linalg.norm(sample - encoding) for sample in student_samples)
    resemblance_threshold = FACE_MATCH_THRESHOLD

    if best_match_score <= resemblance_threshold:
        detected_student[predicted_id] = True
    return detected_student, all_students, len(encodings)

