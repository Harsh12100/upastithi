import streamlit as st

from src.ui.base_layout import style_background_dashboard, style_base_layout, camera_status_badge, CAMERA_STATUS_RINGS

from src.components.header import header_dashboard, portal_topbar
from PIL import Image, ImageEnhance, ImageOps
import numpy as np
from src.pipelines.face_pipeline import predict_attendance, get_face_embeddings, train_classifier
from src.pipelines.voice_pipeline import get_voice_embedding
from src.database.db import get_all_students, create_student, get_student_subjects, get_student_attendance, unenroll_student_to_subject
import time

from src.components.dialog_enroll import enroll_dialog
from src.components.subject_card import subject_card


@st.dialog("Register Your Voice")
def register_voice_dialog(student_id):
    from src.database.config import supabase
    st.write("Record a short phrase like: 'I am present, my name is Harsh'")

    audio_data = st.audio_input("Record your voice")

    if st.button("Save Voice Profile", type='primary', use_container_width=True, key='save_voice'):
        if audio_data:
            with st.spinner("Processing voice..."):
                voice_emb = get_voice_embedding(audio_data.read())
                if voice_emb:
                    supabase.table('students').update(
                        {'voice_embedding': voice_emb}
                    ).eq('id', student_id).execute()
                    st.success("Voice registered successfully!")
                    time.sleep(1)
                    st.rerun()
                else:
                    st.error("Could not process voice, try again!")
        else:
            st.warning("Please record your voice first!")


def student_dashboard():
    student_data = st.session_state.get("student_data")
    if not isinstance(student_data, dict) or not student_data.get("id"):
        st.session_state.student_data = None
        st.session_state.is_logged_in = False
        st.session_state.user_role = None
        return
    student_id = student_data["id"]
    c1, c2 = st.columns(2, vertical_alignment='center', gap='xxlarge')
    with c1:
        if st.button("← Home", type="tertiary", key="student_dashboard_home"):
            st.session_state.login_type = None
            st.session_state.student_data = None
            st.session_state.is_logged_in = False
            st.rerun()
        header_dashboard()
        st.caption("Student portal")
    with c2:
        welcome_col, logout_col = st.columns([3, 1], vertical_alignment="center", gap="small")
        with welcome_col:
            st.subheader(f"Welcome, {student_data['name']}")
        with logout_col:
            if st.button("Logout", type='secondary', key='loginbackbtn', shortcut="control+backspace", use_container_width=True):
                st.session_state['is_logged_in'] = False
                del st.session_state.student_data
                st.rerun()

    c1, c2 = st.columns(2)
    with c1:
        st.header('Your Enrolled Subjects')
    with c2:
        col_a, col_b = st.columns(2)
        with col_a:
            if st.button('Enroll in Subject', type='primary', use_container_width=True):
                enroll_dialog()
        with col_b:
            if st.button('🎤 Register Voice', type='secondary', use_container_width=True):
                register_voice_dialog(student_id)

    st.divider()

    with st.spinner('Loading your enrolled subjects..'):
        subjects = get_student_subjects(student_id)
        logs = get_student_attendance(student_id)

    stats_map = {}

    for log in logs:
        sid = log['subject_id']
        if sid not in stats_map:
            stats_map[sid] = {"total": 0, "attended": 0}
        stats_map[sid]['total'] += 1
        if log.get('is_present'):
            stats_map[sid]['attended'] += 1

    cols = st.columns(2)
    for i, sub_node in enumerate(subjects):
        sub = sub_node['subjects']
        sid = sub['id']

        stats = stats_map.get(sid, {"total": 0, "attended": 0})

        def unenroll_button(sid=sid, sub=sub):
            if st.button("🗑️ Unenroll from this course", type='tertiary', use_container_width=True, key=f"unenroll_{sid}"):
                unenroll_student_to_subject(student_id, sid)
                st.toast(f'Unenrolled from {sub["name"]} successfully!')
                st.rerun()

        with cols[i % 2]:
            subject_card(
                name=sub['name'],
                code=sub['subject_code'],
                section=sub['section'],
                stats=[
                    ('📅', 'Total', stats['total']),
                    ('✅', 'Attended', stats['attended']),
                ],
                footer_callback=unenroll_button
            )


def student_screen():

    style_background_dashboard()
    style_base_layout()

    if st.session_state.get("student_data"):
        student_dashboard()
        return

    portal_topbar("Student")

    st.markdown("""
        <div style="text-align:center; margin: 6px 0 18px;">
            <div style="
                width: 64px; height: 64px; margin: 0 auto 14px;
                border-radius: 20px;
                background: linear-gradient(135deg, #EEF0FE 0%, #E3E7FD 100%);
                border: 1px solid var(--upa-indigo-border);
                display: flex; align-items: center; justify-content: center;
                font-size: 28px;
                animation: upa-fade-up 0.55s var(--upa-ease) both;
            \">🤳</div>
            <h2 style="
                font-family: 'Sora', sans-serif;
                font-size: 1.6rem; font-weight: 700;
                color: var(--upa-text); letter-spacing: -0.6px; margin: 0 0 6px 0;
                animation: upa-fade-up 0.55s var(--upa-ease) 0.06s both;
            \">Sign in with your face</h2>
            <p style="
                color: var(--upa-text-2); font-size: 0.925rem;
                font-family: 'Inter', sans-serif; margin: 0;
                animation: upa-fade-up 0.55s var(--upa-ease) 0.12s both;
            \">Quick, secure and touch-free — no passwords needed</p>
        </div>
    """, unsafe_allow_html=True)

    ring_light_on = st.toggle("Screen Glow", value=True, key="student_ring_light")

    # Live camera ring state: color reflects what the last capture detected.
    face_status = st.session_state.get("face_camera_status", "idle")
    ring_border, ring_glow_rgb = CAMERA_STATUS_RINGS.get(face_status, CAMERA_STATUS_RINGS["idle"])
    if ring_light_on:
        ring_style = f"border: 5px solid {ring_border}; box-shadow: 0 0 18px 4px rgba({ring_glow_rgb}, 0.30), 0 0 36px 10px rgba({ring_glow_rgb}, 0.15);"
    else:
        ring_style = f"border: 3px solid {ring_border}; box-shadow: var(--upa-shadow-md);"
    preview_filter = "brightness(1.08) contrast(1.04)" if ring_light_on else "none"
    st.markdown(f"""
        <style>
        div[data-testid="stCameraInput"] {{
            box-sizing: border-box !important; width: min(100%, 650px) !important;
            margin: 8px auto 16px !important; padding: 8px !important;
            border-radius: 28px !important; background: rgba(255, 255, 255, 0.88) !important;
            backdrop-filter: blur(16px);
            -webkit-backdrop-filter: blur(16px);
            {ring_style} transition: box-shadow .3s var(--upa-ease), border .3s var(--upa-ease), transform .3s var(--upa-ease);
            animation: upa-fade-up 0.55s var(--upa-ease) both;
        }}
        div[data-testid="stCameraInput"]:hover {{
            transform: translateY(-3px);
        }}
        div[data-testid="stCameraInput"] video {{
            width: 100% !important; max-height: 48vh !important; object-fit: contain !important;
            border-radius: 22px !important; filter: {preview_filter};
        }}
        </style>
    """, unsafe_allow_html=True)

    def prepare_face_image(source):
        captured = Image.open(source).convert("RGB")
        brightness = float(np.asarray(captured).mean())
        factor = min(2.6, max(1.0, 112.0 / max(brightness, 1.0)))
        prepared = ImageOps.autocontrast(ImageEnhance.Brightness(captured).enhance(factor), cutoff=1)
        array = np.asarray(prepared)
        gray = array.astype(np.float32).mean(axis=2)
        laplacian = (
            4 * gray[1:-1, 1:-1]
            - gray[:-2, 1:-1] - gray[2:, 1:-1]
            - gray[1:-1, :-2] - gray[1:-1, 2:]
        )
        if float(array.mean()) < 38:
            return None, "The photo is still too dark to verify. Turn on Screen Glow or move closer to a light source."
        if float(laplacian.var()) < 8:
            return None, "The photo looks blurry. Hold still and capture again."
        return array, None

    show_registration = st.session_state.get("verified_face_image") is not None
    if not show_registration:
        st.caption("Center your face, capture once, then turn your head slightly left for the liveness check.")
        st.session_state.setdefault("face_capture_attempt", 0)
        attempt = st.session_state.face_capture_attempt
        first_photo = st.camera_input("Center your face", key=f"student_face_capture_{attempt}")

        # Status pill under the camera reflects the most recent detection result.
        status_message = {
            "idle": "Waiting for your capture",
            "success": "Face detected clearly",
            "warn": "Issue with last capture — see the note below",
            "error": "No face found in last capture",
        }
        camera_status_badge(face_status, status_message.get(face_status, status_message["idle"]))

        liveness_reference = st.session_state.get("face_liveness_reference")

        if liveness_reference is None and first_photo:
            img, quality_error = prepare_face_image(first_photo)
            if quality_error:
                st.session_state.face_camera_status = "warn"
                st.warning(quality_error)
            else:
                embeddings = get_face_embeddings(img)
                if len(embeddings) == 0:
                    st.session_state.face_camera_status = "error"
                    st.warning("Face not found. Center your face and try again.")
                elif len(embeddings) > 1:
                    st.session_state.face_camera_status = "warn"
                    st.warning("More than one face was found. Capture with only your face in view.")
                else:
                    st.session_state.face_camera_status = "success"
                    st.session_state.face_liveness_reference = embeddings[0].tolist()
                    st.rerun()

        elif liveness_reference is not None:
            st.info("For liveness, turn your head slightly left and capture a second photo.")
            attempt = st.session_state.face_capture_attempt
            liveness_photo = st.camera_input("Turn slightly left and capture", key=f"student_liveness_capture_{attempt}")
            if st.button("Start over", type="tertiary", key=f"restart_face_liveness_{attempt}"):
                st.session_state.pop("face_liveness_reference", None)
                st.session_state.face_capture_attempt += 1
                st.rerun()

            if liveness_photo:
                img, quality_error = prepare_face_image(liveness_photo)
                if quality_error:
                    st.session_state.face_camera_status = "warn"
                    st.warning(quality_error)
                else:
                    embeddings = get_face_embeddings(img)
                    if len(embeddings) != 1:
                        st.session_state.face_camera_status = "error"
                        st.warning("Capture one clear face to finish verification.")
                    else:
                        reference = np.asarray(liveness_reference, dtype=np.float64)
                        movement = float(np.linalg.norm(reference - embeddings[0]))
                        if movement < 0.015:
                            st.session_state.face_camera_status = "warn"
                            st.warning("I could not confirm the head movement. Turn slightly left and capture again.")
                        else:
                            st.session_state.verified_face_image = img.tolist()
                            st.session_state.pop("face_liveness_reference", None)
                            show_registration = True
                            with st.spinner("Verifying your face..."):
                                try:
                                    detected, all_ids, num_faces = predict_attendance(img)
                                except Exception as exc:
                                    st.error("Could not connect to the attendance database. Check your internet connection and try again.")
                                    st.exception(exc)
                                    return

                            if detected:
                                student_id = list(detected.keys())[0]
                                all_students = get_all_students()
                                student = next((item for item in all_students if item["id"] == student_id), None)
                                if student:
                                    st.session_state.is_logged_in = True
                                    st.session_state.user_role = "student"
                                    st.session_state.student_data = student
                                    st.session_state.pop("verified_face_image", None)
                                    st.toast(f"Welcome back, {student['name']}")
                                    time.sleep(1)
                                    st.rerun()
                            else:
                                st.info("Face not recognized. You can register this profile below.")

    if show_registration:
        with st.container(border=True):
            st.header('Register new Profile')
            new_name = st.text_input("Enter your name", placeholder='E.g. Harsh')

            st.subheader('Optional : Voice Enrollment')
            st.info("Enroll your voice for voice only attendance")

            audio_data = None
            try:
                audio_data = st.audio_input('Record a short phrase like: I am present, My name is Harsh.')
            except Exception:
                st.error('Audio Data failed!')

            if st.button('Create Account', type='primary', use_container_width=True):
                if new_name:
                    with st.spinner('Creating profile..'):
                        img = np.asarray(st.session_state.get("verified_face_image"))
                        encodings = get_face_embeddings(img)
                        if encodings:
                            face_emb = encodings[0].tolist()

                            voice_emb = None
                            if audio_data:
                                voice_emb = get_voice_embedding(audio_data.read())

                            response_data = create_student(new_name, face_embedding=face_emb, voice_embedding=voice_emb)

                            if response_data:
                                train_classifier()
                                st.session_state.is_logged_in = True
                                st.session_state.user_role = 'student'
                                st.session_state.student_data = response_data[0]
                                st.session_state.pop("verified_face_image", None)
                                st.toast(f'Profile Created! Hi {new_name}!')
                                time.sleep(1)
                                st.rerun()
                        else:
                            st.error('Could not capture your facial features for registration')
                else:
                    st.warning('Please enter your name!')

