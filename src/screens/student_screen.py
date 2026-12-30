import streamlit as st

from src.ui.base_layout import style_background_dashboard, style_base_layout

from src.components.header import header_dashboard, portal_topbar
from PIL import Image, ImageEnhance, ImageOps
import numpy as np
from src.pipelines.face_pipeline import (
    predict_attendance, get_face_embeddings, get_face_observations, train_classifier,
    FACE_MATCH_THRESHOLD, MIN_HEAD_TURN_DELTA,
)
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
                try:
                    voice_emb = get_voice_embedding(audio_data.read())
                    supabase.table('students').update(
                        {'voice_embedding': voice_emb}
                    ).eq('id', student_id).execute()
                    st.success("Voice registered successfully!")
                    st.rerun()
                except Exception as exc:
                    st.error(f"Voice profile could not be saved: {exc}")
        else:
            st.warning("Please record your voice first!")


@st.dialog("Unenroll from subject?")
def confirm_unenroll_dialog(student_id, subject_id, subject_name):
    st.write(f"Are you sure you want to unenroll from **{subject_name}**?")
    cancel_col, confirm_col = st.columns(2)
    with cancel_col:
        if st.button("Cancel", type="secondary", width="stretch", key=f"cancel_unenroll_{subject_id}"):
            st.rerun()
    with confirm_col:
        if st.button("Yes, unenroll", type="primary", width="stretch", key=f"confirm_unenroll_{subject_id}"):
            unenroll_student_to_subject(student_id, subject_id)
            st.toast(f"Unenrolled from {subject_name} successfully!")
            st.rerun()


def student_dashboard():
    student_data = st.session_state.get("student_data")
    if not isinstance(student_data, dict) or not student_data.get("id"):
        st.session_state.student_data = None
        st.session_state.is_logged_in = False
        st.session_state.user_role = None
        return
    student_id = student_data["id"]
    if st.button("← Home", type="tertiary", key="student_dashboard_home"):
        st.session_state.login_type = None
        st.session_state.student_data = None
        st.session_state.is_logged_in = False
        st.rerun()

    logo_col, logout_col = st.columns([4, 1], vertical_alignment="center", gap="medium")
    with logo_col:
        st.markdown("""
            <div style="display:flex;align-items:center;gap:10px;margin:2px 0 12px;">
                <div style="position:relative;display:grid;place-items:center;width:42px;height:42px;flex:none;border-radius:11px;background:#3f4fc0;color:#fff;font:700 21px/1 'Onest',sans-serif;box-shadow:0 4px 12px rgba(63,79,192,.2);">
                    <span style="position:absolute;inset:8px;border:2px solid #dfe2ff;border-radius:6px;"></span>
                    <span style="position:relative;z-index:1;">✓</span>
                </div>
                <strong style="font:700 1.65rem/1 'Playfair Display',Georgia,serif;color:#1d1f2b;">Upasthiti</strong>
            </div>
        """, unsafe_allow_html=True)
    with logout_col:
        if st.button("Logout", type='secondary', key='student_logout', use_container_width=True):
            st.session_state['is_logged_in'] = False
            del st.session_state.student_data
            st.rerun()

    with st.container(key="student_welcome_block"):
        st.markdown("""
            <style>
                .st-key-student_welcome_block [data-testid="stVerticalBlock"] { gap: .1rem !important; }
                .st-key-student_welcome_block h2 { margin-bottom: 0 !important; }
                .st-key-student_welcome_block [data-testid="stCaptionContainer"] { margin-top: 0 !important; }
            </style>
        """, unsafe_allow_html=True)
        st.header(f"Welcome, {student_data['name'].title()}", anchor=False)
        st.caption("Student portal")

    c1, c2 = st.columns(2)
    with c1:
        st.header('Your Enrolled Subjects', anchor=False)
    with c2:
        col_a, col_b = st.columns(2)
        with col_a:
            if st.button('Enroll in Subject', type='primary', use_container_width=True):
                enroll_dialog()
        with col_b:
            if st.button('🎤 Register Voice', type='secondary', use_container_width=True):
                register_voice_dialog(student_id)

    st.divider()

    with st.spinner('Loading your enrolled subjects…'):
        subjects = get_student_subjects(student_id)
        logs = get_student_attendance(student_id)

    stats_map = {}

    for index, log in enumerate(logs):
        sid = log['subject_id']
        if sid not in stats_map:
            stats_map[sid] = {"total": set(), "attended": set()}
        session_id = log.get('timestamp') or log.get('id') or f"attendance-{index}"
        stats_map[sid]['total'].add(session_id)
        if log.get('is_present'):
            stats_map[sid]['attended'].add(session_id)

    cols = st.columns(2)
    for i, sub_node in enumerate(subjects):
        sub = sub_node['subjects']
        sid = sub['id']

        stats = stats_map.get(sid, {"total": set(), "attended": set()})
        total_classes = len(stats['total'])
        attended_classes = len(stats['attended'])
        class_label = "class" if total_classes == 1 else "classes"
        attendance_summary = (
            f"{attended_classes} of {total_classes} {class_label} attended "
            f"({round(attended_classes * 100 / total_classes)}%)"
            if total_classes else "No classes yet"
        )

        def unenroll_button(sid=sid, sub=sub):
            if st.button("🗑️ Unenroll from this subject", type='tertiary', use_container_width=True, key=f"unenroll_{sid}"):
                confirm_unenroll_dialog(student_id, sid, sub['name'])

        with cols[i % 2]:
            subject_card(
                name=sub['name'].title(),
                code=sub['subject_code'].upper(),
                section=sub['section'],
                attendance_summary=attendance_summary,
                footer_callback=unenroll_button
            )


def student_screen():

    style_background_dashboard()
    style_base_layout()

    if st.session_state.get("student_data"):
        student_dashboard()
        return

    portal_topbar("Student", back_shortcut=None, show_subtitle=False)

    register_mode = st.session_state.get("student_register_mode", False)
    liveness_reference = (
        st.session_state.get("student_registration_liveness_reference")
        if register_mode else st.session_state.get("face_liveness_reference")
    )
    second_step = liveness_reference is not None
    st.markdown(f"""
        <style>
        .block-container {{ max-width:1320px !important; padding-top:12px !important; padding-bottom:10px !important; }}
        .brand-lockup {{ margin-bottom:6px !important; }}
        div[data-testid="stCameraInput"] {{
            position:relative !important; display:block !important; box-sizing:border-box !important; overflow:hidden !important; width:100% !important; max-width:100% !important; height:clamp(520px,66vh,680px) !important; min-height:clamp(520px,66vh,680px) !important; margin:6px auto 12px !important;
            padding:10px !important; border-radius:22px !important; background:#fff !important;
            border:1px solid #e8e7e2 !important; box-shadow:0 10px 32px rgba(29,31,43,.06); transition:box-shadow .25s ease,border .25s ease;
        }}
        div[data-testid="stCameraInput"] > div {{ position:static !important; box-sizing:border-box !important; height:calc(100% - 112px) !important; min-height:0 !important; max-height:calc(100% - 112px) !important; overflow:hidden !important; }}
        div[data-testid="stCameraInput"]::after {{ content:''; position:absolute; z-index:5; left:50%; top:43%; transform:translate(-50%,-50%); width:min(40%,240px); height:min(54%,310px); border:3px dashed rgba(104,72,220,.72); border-radius:50%; pointer-events:none; }}
        div[data-testid="stCameraInput"] video, div[data-testid="stCameraInput"] img {{ display:block !important; width:auto !important; max-width:100% !important; height:auto !important; max-height:58vh !important; object-fit:contain !important; border-radius:16px !important; margin:0 auto !important; }}
        div[data-testid="stCameraInput"] label {{ color:#1d1f2b !important; font-weight:600 !important; text-align:center !important; }}
        div[data-testid="stCameraInput"] button {{ position:absolute !important; left:12px !important; right:12px !important; top:auto !important; bottom:12px !important; width:calc(100% - 24px) !important; min-height:48px !important; z-index:8 !important; background:#3f4fc0 !important; color:#fff !important; border:0 !important; border-radius:12px !important; }}
        div[data-testid="stCameraInput"] button * {{ color:#fff !important; }}
        .face-login-heading {{ max-width:1080px; margin:0 auto 14px; color:#1d1f2b; font-size:clamp(1.8rem,3vw,2.5rem); font-weight:700; text-align:center; }}
        .register-corner {{ margin:12px 0 0; display:flex; justify-content:flex-start; }}
        .st-key-student_face_signin_guide {{ height:clamp(520px,66vh,680px) !important; box-sizing:border-box !important; padding:clamp(24px,3vw,38px) !important; background:#fff !important; border:1px solid #efeee9 !important; border-radius:24px !important; box-shadow:0 10px 32px rgba(29,31,43,.035) !important; }}
        .st-key-student_face_signin_guide [data-testid="stVerticalBlock"] {{ height:100% !important; display:flex !important; flex-direction:column !important; justify-content:center !important; }}
        .st-key-student_face_signin_guide h2 {{ margin:0 0 24px; color:#1d1f2b; font-size:clamp(1.55rem,2.2vw,2.15rem); line-height:1.12; letter-spacing:-.035em; }}
        .st-key-student_face_signin_guide .st-key-open_student_registration {{ margin-top:14px !important; }}
        .face-new-here {{ color:#596078; font-weight:600; margin:18px 0 0; }}
        .face-liveness-note {{ margin:18px 0 0; color:#777e8f; font-size:.9rem; line-height:1.45; }}
        .face-step-list {{ display:grid; gap:12px; }}
        .face-step-tile {{ padding:16px 18px; border-radius:16px; background:#f4f4f2; border:1px solid transparent; color:#596078; transition:background .35s ease,transform .35s ease,border-color .35s ease; }}
        .face-step-tile strong {{ display:block; margin-bottom:3px; color:#272938; font-size:1rem; }}
        .face-step-tile span {{ display:block; font-size:clamp(.9rem,1.05vw,1rem); line-height:1.4; }}
        .face-step-tile.is-active {{ background:#eceaff; border-color:#dedaff; transform:translateY(2px); animation:step-tile-arrive .42s cubic-bezier(.2,.8,.2,1) both; }}
        .face-step-tile.is-complete {{ background:#eff8f0; border-color:#d4ead7; color:#365e3d; }}
        .face-step-tile.is-complete strong {{ color:#2f6b3b; }}
        .st-key-student_registration_panel {{ height:clamp(430px,56vh,560px) !important; overflow:auto !important; padding:clamp(20px,2.5vw,32px) !important; border-radius:24px !important; background:#fff !important; border:1px solid #efeee9 !important; box-shadow:0 10px 32px rgba(29,31,43,.035) !important; }}
        .registration-panel-content h2 {{ margin:0 0 22px; color:#1d1f2b; font-size:clamp(1.55rem,2.2vw,2.15rem); line-height:1.12; letter-spacing:-.035em; }}
        @keyframes step-tile-arrive {{ from {{ opacity:.72; transform:translateY(-12px); }} to {{ opacity:1; transform:translateY(2px); }} }}
        .st-key-student_camera_step_2 div[data-testid="stCameraInput"] button {{ font-size:0 !important; }}
        .st-key-student_camera_step_2 div[data-testid="stCameraInput"] button::after {{ content:'Take photo 2 of 2'; font-size:1rem !important; }}
        @media (max-width:800px) {{ .block-container {{padding-top:8px !important;}} div[data-testid="stCameraInput"] {{height:54vh !important;min-height:420px !important;}} .st-key-student_face_signin_guide,.st-key-student_registration_panel {{height:auto !important;min-height:330px !important;}} div[data-testid="stCameraInput"] video, div[data-testid="stCameraInput"] img {{max-height:44vh !important;}} div[data-testid="stCameraInput"]::after {{width:min(46%,220px);height:min(52%,280px);}} }}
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
            return None, "The photo is too dark to verify. Move closer to a light source and capture again."
        if float(laplacian.var()) < 8:
            return None, "The photo looks blurry. Hold still and capture again."
        return array, None

    def single_face_observation(image):
        observations = get_face_observations(image)
        if not observations:
            return None, "No face found. Look straight at the camera and center your face in the oval."
        if len(observations) > 1:
            return None, "More than one face found. Make sure only you are visible, then capture again."
        observation = observations[0]
        if observation["framing_error"]:
            return None, observation["framing_error"]
        return observation, None

    def compare_liveness(reference, observation):
        if not isinstance(reference, dict) or "embedding" not in reference or "yaw" not in reference:
            return "Please start over and capture both photos again."
        identity_distance = float(np.linalg.norm(
            np.asarray(reference["embedding"], dtype=np.float64) - observation["embedding"]
        ))
        if identity_distance > FACE_MATCH_THRESHOLD:
            return "The photos do not match closely enough. Keep the same person in frame and try again."
        yaw_change = abs(float(reference["yaw"]) - observation["yaw"])
        if yaw_change < MIN_HEAD_TURN_DELTA:
            return "Head turn not detected. Turn slightly to either side and capture photo 2 again."
        return None

    show_registration = st.session_state.get("verified_face_image") is not None
    st.session_state.setdefault("face_capture_attempt", 0)
    attempt = st.session_state.face_capture_attempt
    camera_key = f"student_face_capture_{attempt}_{int(second_step)}"
    camera_col, info_col = st.columns([1.65, 1], gap="medium", vertical_alignment="center")
    if register_mode and not show_registration:
        with info_col:
            with st.container(border=True, key="student_registration_panel"):
                if st.button("← Back to face sign in", type="tertiary", key="close_student_registration"):
                    st.session_state.student_register_mode = False
                    st.session_state.pop("student_registration_name", None)
                    st.session_state.pop("student_registration_liveness_reference", None)
                    st.rerun()
                first_class = "is-complete" if second_step else "is-active"
                first_title = "✓ Step 1: Photo captured" if second_step else "Step 1"
                st.markdown(f"""<div class='registration-panel-content'><h2>Register new profile</h2><div class='face-step-list'><div class='face-step-tile {first_class}'><strong>{first_title}</strong><span>Look straight and take a photo.</span></div><div class='face-step-tile {'is-active' if second_step else ''}'><strong>Step 2</strong><span>Turn slightly to either side and take another.</span></div></div></div>""", unsafe_allow_html=True)
                st.session_state.student_registration_name = st.text_input(
                    "Student name", value=st.session_state.get("student_registration_name", ""),
                    placeholder="Enter your name", key="student_registration_name_input"
                )
                if not st.session_state.student_registration_name.strip():
                    st.caption("Enter the student's name to enable the camera.")

    if not show_registration and not register_mode:
        with camera_col:
            with st.container(key=f"student_camera_step_{2 if second_step else 1}"):
                photo = st.camera_input("Take photo 2 of 2" if second_step else "Camera preview", key=camera_key)
            if second_step and st.button("Start over", type="tertiary", key=f"restart_face_liveness_{attempt}"):
                st.session_state.pop("face_liveness_reference", None)
                st.session_state.face_capture_attempt += 1
                st.rerun()
        with info_col:
            with st.container(key="student_face_signin_guide"):
                first_class = "is-complete" if second_step else "is-active"
                first_title = "✓ Step 1: Photo captured" if second_step else "Step 1"
                st.markdown(f"""<div><h2>Sign in with your face</h2><div class='face-step-list'><div class='face-step-tile {first_class}'><strong>{first_title}</strong><span>Look straight and take a photo.</span></div><div class='face-step-tile {'is-active' if second_step else ''}'><strong>Step 2</strong><span>Turn slightly to either side and take another.</span></div></div><p class='face-liveness-note'>Basic head-turn check; it can be fooled by some photo or video attempts.</p></div>""", unsafe_allow_html=True)
                st.markdown("<p class='face-new-here'>New here?</p>", unsafe_allow_html=True)
                if st.button("Register new profile", type="secondary", key="open_student_registration", use_container_width=True):
                    st.session_state.student_register_mode = True
                    st.session_state.pop("face_liveness_reference", None)
                    st.session_state.pop("student_registration_liveness_reference", None)
                    st.rerun()

        if not second_step and photo:
            img, quality_error = prepare_face_image(photo)
            if quality_error:
                st.warning(quality_error)
            else:
                observation, face_error = single_face_observation(img)
                if face_error:
                    st.warning(face_error)
                else:
                    st.session_state.face_liveness_reference = {
                        "embedding": observation["embedding"].tolist(),
                        "yaw": observation["yaw"],
                    }
                    st.rerun()

        elif second_step and photo:
            img, quality_error = prepare_face_image(photo)
            if quality_error:
                st.warning(quality_error)
            else:
                observation, face_error = single_face_observation(img)
                if face_error:
                    st.warning(face_error)
                else:
                    liveness_error = compare_liveness(liveness_reference, observation)
                    if liveness_error:
                        st.warning(liveness_error)
                    else:
                        st.session_state.pop("face_liveness_reference", None)
                        with st.spinner("Verifying your face..."):
                            try:
                                detected, all_ids, num_faces = predict_attendance(
                                    img, encodings=[observation["embedding"]]
                                )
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
                                st.session_state.pop("student_register_mode", None)
                                st.toast(f"Welcome back, {student['name']}")
                                time.sleep(1)
                                st.rerun()
                        else:
                            st.session_state.pop("verified_face_image", None)
                            st.info("This face is not registered yet. Choose Register new profile to create a student account.")
    if register_mode and not show_registration:
        with camera_col:
            if not st.session_state.get("student_registration_name", "").strip():
                st.markdown("<div class='face-guide-card' style='display:flex;align-items:center;text-align:center;'><h2>Camera preview</h2><p>Enter the student's name to start registration.</p></div>", unsafe_allow_html=True)
            else:
                with st.container(key=f"student_camera_step_{2 if second_step else 1}"):
                    photo = st.camera_input("Take photo 2 of 2" if second_step else "Camera preview", key=camera_key)
                if second_step and st.button("Start over", type="tertiary", key=f"restart_registration_liveness_{attempt}"):
                    st.session_state.pop("student_registration_liveness_reference", None)
                    st.session_state.face_capture_attempt += 1
                    st.rerun()
                if photo:
                    img, quality_error = prepare_face_image(photo)
                    if quality_error:
                        st.warning(quality_error)
                    else:
                        observation, face_error = single_face_observation(img)
                        if face_error:
                            st.warning(face_error)
                        elif not second_step:
                            st.session_state.student_registration_liveness_reference = {
                                "embedding": observation["embedding"].tolist(),
                                "yaw": observation["yaw"],
                            }
                            st.rerun()
                        else:
                            liveness_error = compare_liveness(liveness_reference, observation)
                            if liveness_error:
                                st.warning(liveness_error)
                            else:
                                st.session_state.verified_face_image = np.ascontiguousarray(img, dtype=np.uint8).tolist()
                                st.session_state.pop("student_registration_liveness_reference", None)
                                st.rerun()

    if show_registration:
        new_name = st.session_state.get("student_registration_name", "").strip()
        with st.container(border=True):
            st.markdown("### Confirm student profile")
            st.write(f"Registering **{new_name}** with the two captured face photos.")
            if st.button("Create student profile", type="primary", use_container_width=True, key="create_student_profile"):
                if new_name.strip():
                    with st.spinner("Creating student profile..."):
                        img = np.asarray(st.session_state.get("verified_face_image"), dtype=np.uint8)
                        img = np.ascontiguousarray(img)
                        encodings = get_face_embeddings(img)
                        if encodings:
                            response_data = create_student(new_name.strip(), face_embedding=encodings[0].tolist())
                            if response_data:
                                train_classifier()
                                st.session_state.is_logged_in = True
                                st.session_state.user_role = "student"
                                st.session_state.student_data = response_data[0]
                                st.session_state.pop("verified_face_image", None)
                                st.session_state.pop("student_register_mode", None)
                                st.session_state.pop("student_registration_name", None)
                                st.toast(f"Profile created! Hi {new_name.strip()}!")
                                time.sleep(1)
                                st.rerun()
                            else:
                                st.error("Could not create the profile. Please try again.")
                        else:
                            st.error("Could not read the face from the captured photo. Please start again.")
                else:
                    st.warning("Please enter the student's name.")
