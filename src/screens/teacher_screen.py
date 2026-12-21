import streamlit as st

from src.ui.base_layout import style_background_dashboard, style_base_layout, style_login_panel

from src.components.header import header_dashboard, portal_topbar
from src.components.subject_card import subject_card
from src.database.db import check_teacher_exists, create_teacher, teacher_login, get_teacher_subjects, get_attendance_for_teacher
from src.components.dialog_create_subject import create_subject_dialog
from src.components.dialog_share_subject import share_subject_dialog
from src.components.dialog_add_photo import add_photos_dialog

from src.pipelines.face_pipeline import predict_attendance
from src.components.dialog_attendance_results import attendance_result_dialog
import numpy as np

from datetime import datetime

import pandas as pd

from src.database.config import supabase

from src.components.dialog_voice_attendance import voice_attendance_dialog


def teacher_screen():
    style_background_dashboard()
    style_base_layout()

    if "teacher_data" in st.session_state:
        teacher_dashboard()
    elif 'teacher_login_type' not in st.session_state or st.session_state.teacher_login_type == "login":
        teacher_screen_login()
    elif st.session_state.teacher_login_type == "register":
        teacher_screen_register()


def teacher_dashboard():
    teacher_data = st.session_state.teacher_data
    c1, c2 = st.columns(2, vertical_alignment='center', gap='xxlarge')
    with c1:
        if st.button("← Home", type="tertiary", key="teacher_dashboard_home"):
            st.session_state.login_type = None
            st.session_state.teacher_data = None
            st.session_state.is_logged_in = False
            st.rerun()
        header_dashboard()
        st.caption("Teacher portal")
    with c2:
        welcome_col, logout_col = st.columns([3, 1], vertical_alignment="center", gap="small")
        with welcome_col:
            st.subheader(f"Welcome, {teacher_data['name']}")
        with logout_col:
            if st.button("Logout", type='secondary', key='loginbackbtn', shortcut="control+backspace", use_container_width=True):
                st.session_state['is_logged_in'] = False
                del st.session_state.teacher_data
                st.rerun()

    if "current_teacher_tab" not in st.session_state:
        st.session_state.current_teacher_tab = 'take_attendance'

    tab1, tab2, tab3 = st.columns(3)

    # Smooth active-state pill styling for the dashboard navigation tabs.
    st.markdown("""
        <style>
            .st-key-tab_take_attendance button, .st-key-tab_manage_subjects button,
            .st-key-tab_attendance_records button {
                transition: background 0.3s var(--upa-ease), color 0.3s var(--upa-ease),
                    box-shadow 0.3s var(--upa-ease), transform 0.2s var(--upa-ease) !important;
                border-radius: 12px !important;
            }
        </style>
    """, unsafe_allow_html=True)

    with tab1:
        type1 = "primary" if st.session_state.current_teacher_tab == 'take_attendance' else "tertiary"
        if st.button('Take Attendance', type=type1, use_container_width=True, key='tab_take_attendance'):
            st.session_state.current_teacher_tab = 'take_attendance'
            st.rerun()

    with tab2:
        type2 = "primary" if st.session_state.current_teacher_tab == 'manage_subjects' else "tertiary"
        if st.button('Manage Subjects', type=type2, use_container_width=True, key='tab_manage_subjects'):
            st.session_state.current_teacher_tab = 'manage_subjects'
            st.rerun()

    with tab3:
        type3 = "primary" if st.session_state.current_teacher_tab == 'attendance_records' else "tertiary"
        if st.button('Attendance Records', type=type3, use_container_width=True, key='tab_attendance_records'):
            st.session_state.current_teacher_tab = 'attendance_records'
            st.rerun()

    st.divider()

    if st.session_state.current_teacher_tab == "take_attendance":
        teacher_tab_take_attendance()
    if st.session_state.current_teacher_tab == "manage_subjects":
        teacher_tab_manage_subjects()
    if st.session_state.current_teacher_tab == "attendance_records":
        teacher_tab_attendance_records()



def teacher_tab_take_attendance():
    teacher_id = st.session_state.teacher_data['id']
    st.header('Take AI Attendance')

    if 'attendance_images' not in st.session_state:
        st.session_state.attendance_images = []

    subjects = get_teacher_subjects(teacher_id)

    if not subjects:
        st.warning('You haven\'t created any subjects yet! Please create one to begin!')
        return

    subject_options = {
        f"{s['name']} - {s['subject_code']}": s['id']
        for s in subjects
    }

    col1, col2 = st.columns([3, 1], vertical_alignment='bottom')
    with col1:
        selected_subject_label = st.selectbox('Select Subject', options=list(subject_options.keys()))
    with col2:
        if st.button('Add Photos', type='primary', use_container_width=True):
            add_photos_dialog()

    selected_subject_id = subject_options[selected_subject_label]

    st.divider()

    if st.session_state.attendance_images:
        st.header('Added Photos')
        gallery_cols = st.columns(4)
        for idx, img in enumerate(st.session_state.attendance_images):
            with gallery_cols[idx % 4]:
                st.image(img, use_container_width=True, caption=f'Photo {idx+1}')

    has_photos = bool(st.session_state.attendance_images)
    c1, c2, c3 = st.columns(3)

    with c1:
        if st.button('Clear all photos', use_container_width=True, type='tertiary', disabled=not has_photos):
            st.session_state.attendance_images = []
            st.rerun()

    with c2:
        if st.button('Run Face Analysis', use_container_width=True, type='secondary', disabled=not has_photos):
            with st.spinner('Deep scanning classroom photos...'):
                all_detected_ids = {}

                for idx, img in enumerate(st.session_state.attendance_images):
                    img_np = np.array(img.convert('RGB'))
                    detected, all_students, face_count = predict_attendance(img_np)

                    if detected:
                        for sid in detected.keys():
                            all_detected_ids.setdefault(sid, []).append(f"Photo {idx+1}")

                enrolled_res = supabase.table('subject_students').select(
                    "*, students!subject_students_student_id_fkey(*)"
                ).eq('subject_id', selected_subject_id).execute()
                enrolled_students = enrolled_res.data

                results, attendance_to_log = [], []

                if not enrolled_students:
                    st.warning('No students enrolled in this course')
                else:
                    current_timestamp = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")

                    for node in enrolled_students:
                        student = node['students']
                        sources = all_detected_ids.get(student['id'], [])
                        is_present = len(sources) > 0

                        results.append({
                            "Name": student['name'],
                            "ID": student['id'],
                            "Source": ", ".join(sources) if is_present else "-",
                            "Status": "✅ Present" if is_present else "❌ Absent"
                        })

                        attendance_to_log.append({
                            'student_id': student['id'],
                            'student_name': student['name'],
                            'subject_id': selected_subject_id,
                            'timestamp': current_timestamp,
                            'is_present': bool(is_present)
                        })

                if results:
                    attendance_result_dialog(pd.DataFrame(results), attendance_to_log)
                else:
                    st.warning("No attendance data to show")

    with c3:
        if st.button('Use Voice Attendance', type='primary', use_container_width=True):
            voice_attendance_dialog(selected_subject_id)


def teacher_tab_manage_subjects():
    teacher_id = st.session_state.teacher_data['id']
    col1, col2 = st.columns(2)
    with col1:
        st.header('Manage Subjects')
    with col2:
        if st.button('Create New Subject', use_container_width=True):
            create_subject_dialog(teacher_id)

    subjects = get_teacher_subjects(teacher_id)
    if subjects:
        for sub in subjects:
            student_count = 0
            if sub.get('subject_students'):
                if isinstance(sub['subject_students'], list) and len(sub['subject_students']) > 0:
                    student_count = sub['subject_students'][0].get('count', 0)

            class_count = len(sub.get('attendance_logs', []))
            stats = [
                ("🫂", "Students", student_count),
                ("🕰️", "Classes", class_count),
            ]

            def share_btn(sub=sub):
                if st.button(f"Share Code: {sub['name']}", key=f"share_{sub['subject_code']}"):
                    share_subject_dialog(sub['name'], sub['subject_code'])
                st.space()

            subject_card(
                name=sub['name'],
                code=sub['subject_code'],
                section=sub['section'],
                stats=stats,
                footer_callback=share_btn
            )
    else:
        st.info("NO SUBJECTS FOUND. CREATE ONE ABOVE")


def teacher_tab_attendance_records():
    st.header('Attendance Records')

    teacher_id = st.session_state.teacher_data['id']
    records = get_attendance_for_teacher(teacher_id)

    if not records:
        return

    data = []
    for r in records:
        ts = r.get('timestamp')
        data.append({
            "ts_group": ts.split(".")[0] if ts else None,
            "Time": datetime.fromisoformat(ts).strftime("%Y-%m-%d %I:%M %p") if ts else "N/A",
            "Subject": r['subjects']['name'],
            "Subject Code": r['subjects']['subject_code'],
            "is_present": bool(r.get('is_present', False))
        })

    df = pd.DataFrame(data)

    summary = (
        df.groupby(['ts_group', 'Time', 'Subject', 'Subject Code'])
        .agg(
            Present_Count=('is_present', 'sum'),
            Total_Count=('is_present', 'count')
        ).reset_index()
    )

    summary['Attendance Stats'] = (
        "✅ " + summary['Present_Count'].astype(str) + " / "
        + summary['Total_Count'].astype(str) + ' Students'
    )

    display_df = (
        summary.sort_values(by='ts_group', ascending=False)
        [['Time', 'Subject', 'Subject Code', 'Attendance Stats']]
    )

    st.dataframe(display_df, use_container_width=True, hide_index=True)


def login_teacher(username, password):
    if not username or not password:
        return False
    teacher = teacher_login(username, password)
    if teacher:
        st.session_state.user_role = 'teacher'
        st.session_state.teacher_data = teacher
        st.session_state.is_logged_in = True
        return True
    return False


def teacher_screen_login():
    portal_topbar("Teacher")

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
            \">👋</div>
            <h2 style="
                font-family: 'Sora', sans-serif;
                font-size: 1.6rem; font-weight: 700;
                color: var(--upa-text); letter-spacing: -0.6px; margin: 0 0 6px 0;
                animation: upa-fade-up 0.55s var(--upa-ease) 0.06s both;
            \">Welcome back</h2>
            <p style="
                color: var(--upa-text-2); font-size: 0.925rem;
                font-family: 'Inter', sans-serif; margin: 0;
                animation: upa-fade-up 0.55s var(--upa-ease) 0.12s both;
            \">Sign in to your teacher workspace to continue</p>
        </div>
    """, unsafe_allow_html=True)

    style_login_panel([
        'teacher_login_username', 'teacher_login_password',
        'toggle_teacher_password', 'teacher_login_submit',
        'teacher_create_account',
    ])

    teacher_username = st.text_input("Enter username", placeholder="Enter username", key="teacher_login_username")
    password_visible = st.session_state.get("show_teacher_password", False)
    st.markdown("""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Material+Symbols+Outlined');
        .st-key-teacher_login_username, .st-key-teacher_login_password,
        .st-key-toggle_teacher_password, .st-key-teacher_login_submit,
        .st-key-teacher_create_account { max-width: 520px !important; margin-left: auto !important; margin-right: auto !important; }
        .st-key-teacher_login_password input {
            -webkit-text-security: disc;
        }
        .st-key-toggle_teacher_password button {
            min-height: 48px !important;
            width: 48px !important;
            padding: 0 !important;
            border-radius: 12px !important;
            background: var(--upa-surface) !important;
            border: 1px solid var(--upa-border-strong) !important;
            transition: border-color 0.25s var(--upa-ease), box-shadow 0.25s var(--upa-ease) !important;
        }
        .st-key-toggle_teacher_password button:hover {
            border-color: var(--upa-indigo) !important;
            box-shadow: 0 0 0 3px rgba(79, 70, 229, 0.10) !important;
        }
        .st-key-toggle_teacher_password button p {
            font-family: "Material Symbols Outlined" !important;
            font-size: 24px !important;
            font-variation-settings: "FILL" 0, "wght" 400, "GRAD" 0, "opsz" 24;
        }
        </style>
    """, unsafe_allow_html=True)
    if password_visible:
        st.markdown("<style>.st-key-teacher_login_password input { -webkit-text-security: none !important; }</style>", unsafe_allow_html=True)
    password_col, toggle_col = st.columns([20, 1], vertical_alignment="bottom", gap="small")
    with password_col:
        teacher_pass = st.text_input(
            "Enter password",
            type="default",
            placeholder="Enter password",
            key="teacher_login_password",
        )
    with toggle_col:
        if st.button(
            "visibility_off" if password_visible else "visibility",
            key="toggle_teacher_password",
            help="Hide password" if password_visible else "Show password",
            type="tertiary",
        ):
            st.session_state.show_teacher_password = not password_visible
            st.rerun()

    if st.button('Login', type='primary', shortcut='control+enter', use_container_width=True, key='teacher_login_submit'):
        if login_teacher(teacher_username, teacher_pass):
            st.toast("Welcome back!", icon="👋")
            import time
            time.sleep(1)
            st.rerun()
        else:
            st.error("Invalid username and password combo")

    if st.button('Create an account', type="tertiary", use_container_width=True, key='teacher_create_account'):
        st.session_state.teacher_login_type = 'register'



def register_teacher(teacher_username, teacher_name, teacher_pass, teacher_pass_confirm):
    if not teacher_username or not teacher_name or not teacher_pass:
        return False, "All Fields are required!"
    if check_teacher_exists(teacher_username):
        return False, "This username already has an account. Choose Login Instead to sign in, or use a different username to register."
    if teacher_pass != teacher_pass_confirm:
        return False, "Password doesn't match"
    try:
        create_teacher(teacher_username, teacher_pass, teacher_name)
        return True, "Successfully Created! Login Now"
    except Exception as e:
        st.error(f"Error: {str(e)}")
        return False, str(e)


def teacher_screen_register():
    portal_topbar("Teacher")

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
            \">🚀</div>
            <h2 style="
                font-family: 'Sora', sans-serif;
                font-size: 1.6rem; font-weight: 700;
                color: var(--upa-text); letter-spacing: -0.6px; margin: 0 0 6px 0;
                animation: upa-fade-up 0.55s var(--upa-ease) 0.06s both;
            \">Create your account</h2>
            <p style="
                color: var(--upa-text-2); font-size: 0.925rem;
                font-family: 'Inter', sans-serif; margin: 0;
                animation: upa-fade-up 0.55s var(--upa-ease) 0.12s both;
            \">Set up your teacher profile in under a minute</p>
        </div>
    """, unsafe_allow_html=True)

    style_login_panel([
        'teacher_register_username', 'teacher_register_name',
        'register_teacher_password', 'confirm_teacher_password',
        'toggle_register_password', 'toggle_confirm_password',
        'teacher_register_submit', 'teacher_back_to_login',
    ])

    teacher_username = st.text_input("Enter username", placeholder="Choose a username", key="teacher_register_username")
    teacher_name = st.text_input("Enter name", placeholder="Your name", key="teacher_register_name")
    register_password_visible = st.session_state.get("show_register_password", False)
    confirm_password_visible = st.session_state.get("show_confirm_password", False)
    st.markdown("""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Material+Symbols+Outlined');
        .st-key-teacher_register_username, .st-key-teacher_register_name,
        .st-key-register_teacher_password, .st-key-confirm_teacher_password,
        .st-key-toggle_register_password, .st-key-toggle_confirm_password,
        .st-key-teacher_register_submit, .st-key-teacher_back_to_login {
            max-width: 520px !important; margin-left: auto !important; margin-right: auto !important;
        }
        .st-key-register_teacher_password input,
        .st-key-confirm_teacher_password input { -webkit-text-security: disc; }
        .st-key-toggle_register_password button,
        .st-key-toggle_confirm_password button {
            min-height: 48px !important; width: 48px !important; padding: 0 !important;
            border-radius: 12px !important; background: var(--upa-surface) !important;
            border: 1px solid var(--upa-border-strong) !important;
            transition: border-color 0.25s var(--upa-ease), box-shadow 0.25s var(--upa-ease) !important;
        }
        .st-key-toggle_register_password button:hover,
        .st-key-toggle_confirm_password button:hover {
            border-color: var(--upa-indigo) !important;
            box-shadow: 0 0 0 3px rgba(79, 70, 229, 0.10) !important;
        }
        .st-key-toggle_register_password button p,
        .st-key-toggle_confirm_password button p {
            font-family: "Material Symbols Outlined" !important; font-size: 24px !important;
            font-variation-settings: "FILL" 0, "wght" 400, "GRAD" 0, "opsz" 24;
        }
        </style>
    """, unsafe_allow_html=True)
    if register_password_visible:
        st.markdown("<style>.st-key-register_teacher_password input { -webkit-text-security: none !important; }</style>", unsafe_allow_html=True)
    if confirm_password_visible:
        st.markdown("<style>.st-key-confirm_teacher_password input { -webkit-text-security: none !important; }</style>", unsafe_allow_html=True)

    pass_col, pass_eye_col = st.columns([20, 1], vertical_alignment="bottom", gap="small")
    with pass_col:
        teacher_pass = st.text_input("Enter password", type="default", placeholder="Enter password", key="register_teacher_password")
    with pass_eye_col:
        if st.button("visibility_off" if register_password_visible else "visibility", key="toggle_register_password", help="Hide password" if register_password_visible else "Show password", type="tertiary"):
            st.session_state.show_register_password = not register_password_visible
            st.rerun()

    confirm_col, confirm_eye_col = st.columns([20, 1], vertical_alignment="bottom", gap="small")
    with confirm_col:
        teacher_pass_confirm = st.text_input("Confirm your password", type="default", placeholder="Enter password", key="confirm_teacher_password")
    with confirm_eye_col:
        if st.button("visibility_off" if confirm_password_visible else "visibility", key="toggle_confirm_password", help="Hide password" if confirm_password_visible else "Show password", type="tertiary"):
            st.session_state.show_confirm_password = not confirm_password_visible
            st.rerun()

    if st.button('Register now', type='primary', shortcut='control+enter', use_container_width=True, key='teacher_register_submit'):
        success, message = register_teacher(teacher_username, teacher_name, teacher_pass, teacher_pass_confirm)
        if success:
            st.success(message)
            import time
            time.sleep(2)
            st.session_state.teacher_login_type = "login"
            st.rerun()
        else:
            st.error(message)

    if st.button('Back to login', type="tertiary", use_container_width=True, key='teacher_back_to_login'):
        st.session_state.teacher_login_type = 'login'

