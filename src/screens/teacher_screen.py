import streamlit as st

from src.ui.base_layout import style_background_dashboard, style_base_layout

from src.components.header import header_dashboard, portal_topbar
from src.components.subject_card import subject_card
from src.database.db import check_teacher_exists, create_teacher, teacher_login, get_teacher_subjects, get_attendance_for_teacher, create_attendance
from src.components.dialog_create_subject import create_subject_dialog
from src.components.dialog_share_subject import share_subject_dialog
from src.components.dialog_add_photo import add_photos_dialog

from src.pipelines.face_pipeline import predict_attendance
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
    brand_col, tabs_col, user_col = st.columns([1.2, 2.4, 1.2], vertical_alignment='center', gap='medium')
    with brand_col:
        if st.button("← Home", type="tertiary", key="teacher_dashboard_home"):
            st.session_state.login_type = None
            st.session_state.teacher_data = None
            st.session_state.is_logged_in = False
            st.rerun()
        header_dashboard()
    with user_col:
        st.caption(f"Teacher, {teacher_data['name']}")
        if st.button("Log out", type='secondary', key='loginbackbtn', shortcut="control+backspace", width="stretch"):
            st.session_state['is_logged_in'] = False
            del st.session_state.teacher_data
            st.rerun()

    valid_tabs = {"take_attendance", "manage_subjects", "attendance_records"}
    if st.session_state.get("current_teacher_tab") not in valid_tabs:
        st.session_state.current_teacher_tab = 'take_attendance'
    st.session_state.setdefault("teacher_tab_epoch", 0)

    def switch_teacher_tab(tab_name):
        if st.session_state.current_teacher_tab != tab_name:
            st.session_state.current_teacher_tab = tab_name
            st.session_state.teacher_tab_epoch += 1
        st.rerun()

    with tabs_col:
        tab1, tab2, tab3 = st.columns(3)

        with tab1:
            type1 = "primary" if st.session_state.current_teacher_tab == 'take_attendance' else "secondary"
            if st.button('Attendance', type=type1, width="stretch"):
                switch_teacher_tab('take_attendance')

        with tab2:
            type2 = "primary" if st.session_state.current_teacher_tab == 'manage_subjects' else "secondary"
            if st.button('Subjects', type=type2, width="stretch"):
                switch_teacher_tab('manage_subjects')

        with tab3:
            type3 = "primary" if st.session_state.current_teacher_tab == 'attendance_records' else "secondary"
            if st.button('Records', type=type3, width="stretch"):
                switch_teacher_tab('attendance_records')

    st.divider()

    active_tab = st.session_state.current_teacher_tab
    tab_epoch = st.session_state.teacher_tab_epoch
    with st.container(key=f"teacher_tab_content_{active_tab}_{tab_epoch}"):
        if active_tab == "take_attendance":
            teacher_tab_take_attendance()
        elif active_tab == "manage_subjects":
            teacher_tab_manage_subjects()
        else:
            teacher_tab_attendance_records()



def teacher_tab_take_attendance():
    teacher_id = st.session_state.teacher_data['id']
    st.header('Take attendance')

    if 'attendance_images' not in st.session_state:
        st.session_state.attendance_images = []

    subjects = get_teacher_subjects(teacher_id)

    if not subjects:
        st.warning('You haven\'t created any subjects yet! Please create one to begin!')
        return

    subject_ids = [subject['id'] for subject in subjects]
    if st.session_state.get('attendance_subject_id') not in subject_ids:
        st.session_state.attendance_subject_id = subject_ids[0]
    selected_subject_id = st.session_state.attendance_subject_id
    has_photos = bool(st.session_state.attendance_images)
    left, center, right = st.columns([1.05, 1.9, 1.2], gap="small")

    with left:
        with st.container(border=True, height=430):
            st.markdown("**Your subjects**")
            with st.container(key="attendance_subject_list"):
                for subject in subjects:
                    active = subject['id'] == selected_subject_id
                    with st.expander(
                        f"{'✓  ' if active else ''}{subject['name']}",
                        expanded=active,
                    ):
                        st.caption(f"Section {subject.get('section', '—')} · Code {subject.get('subject_code', '—')}")
                        if active:
                            st.markdown("**Selected for attendance**")
                        elif st.button('Select subject', key=f"attendance_subject_{subject['id']}", width='stretch'):
                            st.session_state.attendance_subject_id = subject['id']
                            st.session_state.attendance_review = None
                            st.rerun()

    with center:
        with st.container(border=True, height=430):
            st.markdown("**Classroom photo preview**")
            with st.container(key="attendance_preview_panel"):
                if st.session_state.attendance_images:
                    gallery_cols = st.columns(min(3, len(st.session_state.attendance_images)))
                    for idx, img in enumerate(st.session_state.attendance_images):
                        with gallery_cols[idx % len(gallery_cols)]:
                            st.image(img, width="stretch", caption=f'Photo {idx + 1}')
                else:
                    st.markdown("<div class='attendance-face-icons'><span class='attendance-face-icon'></span><span class='attendance-face-icon'></span><span class='attendance-face-icon'></span></div>", unsafe_allow_html=True)
                action_left, action_right = st.columns([1, 1])
                with action_left:
                    if st.button('Add photos', type='secondary', width="stretch", key='attendance_add_photos'):
                        add_photos_dialog()
                with action_right:
                    if st.button('Run face analysis', type='primary', width="stretch", disabled=not has_photos, key='attendance_run_analysis'):
                        with st.spinner('Deep scanning classroom photos...'):
                            all_detected_ids = {}
                            for idx, img in enumerate(st.session_state.attendance_images):
                                img_np = np.array(img.convert('RGB'))
                                detected, all_students, face_count = predict_attendance(img_np)
                                if detected:
                                    for sid in detected.keys():
                                        all_detected_ids.setdefault(sid, []).append(f"Photo {idx+1}")

                            enrolled_res = supabase.table('subject_students').select(
                                "student_id, student_name"
                            ).eq('subject_id', selected_subject_id).execute()
                            enrolled_students = enrolled_res.data
                            results, attendance_to_log = [], []
                            if not enrolled_students:
                                st.warning('No students enrolled in this subject')
                            else:
                                current_timestamp = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
                                for student in enrolled_students:
                                    student_id = student['student_id']
                                    sources = all_detected_ids.get(student_id, [])
                                    is_present = len(sources) > 0
                                    results.append({
                                        "Name": student.get('student_name') or 'Student', "ID": student_id,
                                        "Source": ", ".join(sources) if is_present else "-",
                                        "Status": "✅ Present" if is_present else "❌ Absent"
                                    })
                                    attendance_to_log.append({
                                        'student_id': student_id,
                                        'student_name': student.get('student_name') or 'Student',
                                        'subject_id': selected_subject_id, 'timestamp': current_timestamp,
                                        'is_present': bool(is_present)
                                    })
                            if results:
                                st.session_state.attendance_review = (results, attendance_to_log)
                                st.rerun()
                            else:
                                st.warning("No attendance data to show")

    with right:
        with st.container(border=True, height=430, key="attendance_review_panel"):
            st.markdown("**Review before saving**")
            review = st.session_state.get('attendance_review')
            if review:
                results, logs = review
                for row in results:
                    present = row['Status'] == '✅ Present'
                    status = 'Present' if present else 'Absent'
                    color = '#e1e5ff' if present else '#ffd5d5'
                    st.markdown(
                        f"<div class='attendance-review-row'><span>{row['Name']}</span><b style='color:{color}'>{status}</b></div>",
                        unsafe_allow_html=True,
                    )
                if st.button('Save attendance', type='primary', width='stretch'):
                    create_attendance(logs)
                    st.session_state.attendance_review = None
                    st.session_state.attendance_images = []
                    st.success('Attendance saved.')
                    st.rerun()
            else:
                st.markdown(
                    "<div class='review-empty'>Run face analysis to show each student's name and status.</div>",
                    unsafe_allow_html=True,
                )
                st.button('Save attendance', type='primary', width='stretch', disabled=True)

    _, voice_action, clear_action = st.columns([1.05, 1.9, 1.2], gap="small")
    with voice_action:
        if st.button('Use voice attendance', type='secondary', width='stretch'):
            voice_attendance_dialog(selected_subject_id)
    with clear_action:
        if st.button('Clear all photos', type='tertiary', width='stretch', disabled=not has_photos):
            st.session_state.attendance_images = []
            st.session_state.attendance_review = None
            st.rerun()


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
            student_count = sub.get('total_students', 0)
            class_count = sub.get('total_classes', 0)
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

    today = datetime.now().date()
    st.subheader(f"Today's attendance · {today.strftime('%A, %d %B %Y')}")
    if not records:
        st.info("No attendance has been recorded yet.")
        return

    data = []
    for r in records:
        ts = r.get('timestamp')
        try:
            recorded_at = datetime.fromisoformat(ts.replace('Z', '+00:00')) if ts else None
        except (TypeError, ValueError):
            recorded_at = None
        data.append({
            "ts_group": ts.split(".")[0] if ts else None,
            "Date": recorded_at.strftime('%d %B %Y') if recorded_at else 'N/A',
            "Day": recorded_at.strftime('%A') if recorded_at else 'N/A',
            "Time": recorded_at.strftime("%I:%M %p") if recorded_at else "N/A",
            "recorded_date": recorded_at.date() if recorded_at else None,
            "Student ID": r.get('student_id'),
            "Name": r.get('student_name') or 'Student',
            "Subject": r['subjects']['name'],
            "Subject Code": r['subjects']['subject_code'],
            "is_present": bool(r.get('is_present', False))
        })

    df = pd.DataFrame(data)
    today_rows = df[df['recorded_date'] == today]
    present_today = today_rows[today_rows['is_present']]
    total_today = len(today_rows)
    metric_present, metric_absent, metric_total = st.columns(3)
    metric_present.metric('Present today', len(present_today))
    metric_absent.metric('Absent today', total_today - len(present_today))
    metric_total.metric('Attendance entries', total_today)

    if present_today.empty:
        st.info("No students marked present today yet.")
    else:
        st.markdown('**Present students today**')
        present_display = present_today[['Name', 'Subject', 'Subject Code', 'Date', 'Day', 'Time']].sort_values(
            ['Subject', 'Time', 'Name'], ascending=[True, False, True]
        )
        st.dataframe(present_display, use_container_width=True, hide_index=True)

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

    st.markdown('**All attendance sessions**')
    st.dataframe(display_df, use_container_width=True, hide_index=True)

    session_rows = (
        df[df['ts_group'].notna()]
        .groupby(['Subject Code', 'Subject', 'Student ID', 'Name', 'ts_group'], as_index=False)
        .agg(is_present=('is_present', 'max'))
    )
    total_classes = session_rows.groupby(['Subject Code', 'Subject'])['ts_group'].nunique()
    classes_attended = session_rows[session_rows['is_present']].groupby(
        ['Subject Code', 'Subject', 'Student ID', 'Name']
    )['ts_group'].nunique()

    export_df = df.copy()
    export_df['Classes Attended'] = [
        int(classes_attended.get((row['Subject Code'], row['Subject'], row['Student ID'], row['Name']), 0))
        for _, row in export_df.iterrows()
    ]
    export_df['Total Classes'] = [
        int(total_classes.get((row['Subject Code'], row['Subject']), 0))
        for _, row in export_df.iterrows()
    ]
    export_df['Attendance Percentage'] = export_df.apply(
        lambda row: round(row['Classes Attended'] * 100 / row['Total Classes'], 1)
        if row['Total Classes'] else 0.0,
        axis=1,
    )
    export_df['Status'] = export_df['is_present'].map({True: 'Present', False: 'Absent'})
    csv_columns = [
        'Name', 'Student ID', 'Subject', 'Subject Code', 'Day', 'Date', 'Time',
        'Status', 'Classes Attended', 'Total Classes', 'Attendance Percentage',
    ]
    csv_data = export_df[csv_columns].to_csv(index=False).encode('utf-8-sig')
    st.download_button(
        'Download attendance CSV',
        data=csv_data,
        file_name=f"upasthiti_attendance_{today.isoformat()}.csv",
        mime='text/csv',
        type='primary',
        key='download_attendance_csv',
    )


def login_teacher(email, password):
    if not email or not password:
        return False
    teacher = teacher_login(email.strip().lower(), password)
    if teacher:
        st.session_state.user_role = 'teacher'
        st.session_state.teacher_data = teacher
        st.session_state.is_logged_in = True
        return True
    return False


def teacher_screen_login():
    portal_topbar("Teacher")
    registered_name = st.session_state.pop("admin_registered_name", None)
    if registered_name:
        st.success(f'You are registered as "{registered_name}". Please sign in.')
    st.markdown("""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Material+Symbols+Outlined');
        .admin-signin-decorations { position:fixed; inset:0; z-index:0; overflow:hidden; pointer-events:none; }
        .admin-signin-decorations svg { position:absolute; width:clamp(44px,7vw,92px); height:auto; fill:none; stroke:#c9cbed; stroke-width:5; stroke-linecap:round; stroke-linejoin:round; opacity:.82; animation:admin-float 7s ease-in-out infinite alternate; }
        .admin-signin-decorations svg:nth-child(1) { left:5%; top:22%; --tilt:-12deg; }
        .admin-signin-decorations svg:nth-child(2) { right:8%; top:16%; width:clamp(38px,5vw,68px); --tilt:11deg; animation-delay:-2s; }
        .admin-signin-decorations svg:nth-child(3) { left:10%; bottom:18%; width:clamp(30px,4vw,52px); --tilt:7deg; animation-delay:-4s; }
        .admin-signin-decorations svg:nth-child(4) { right:7%; bottom:17%; --tilt:-9deg; animation-delay:-1s; }
        .admin-signin-decorations svg:nth-child(5) { left:47%; bottom:8%; width:clamp(26px,3vw,42px); --tilt:15deg; animation-delay:-3s; }
        .admin-signin-decorations svg:nth-child(6) { left:31%; top:12%; width:clamp(24px,3.4vw,46px); --tilt:5deg; animation-delay:-5s; }
        .admin-signin-decorations svg:nth-child(7) { right:29%; bottom:12%; width:clamp(32px,4.2vw,58px); --tilt:-15deg; animation-delay:-2.8s; }
        @keyframes admin-float { from { transform:translate3d(0,-7px,0) rotate(var(--tilt)); } to { transform:translate3d(6px,10px,0) rotate(calc(var(--tilt) + 5deg)); } }
        .st-key-admin_signin_card { position:relative !important; z-index:1 !important; max-width: 460px !important; margin: clamp(14px,3vh,30px) auto 0 !important; padding: clamp(22px,2.2vw,30px) !important; background:#fff !important; border:0 !important; border-radius:22px !important; box-shadow:0 16px 46px rgba(29,31,43,.07) !important; }
        .brand-lockup { gap:9px !important; margin:0 0 10px !important; }
        .brand-icon { width:42px !important; height:42px !important; border-radius:10px !important; font-size:20px !important; }
        .brand-icon::before { inset:7px !important; border-radius:5px !important; }
        .brand-lockup strong { font-size:1.55rem !important; }
        .brand-lockup small { font-size:.75rem !important; margin-top:2px !important; }
        .st-key-admin_signin_card h3 { margin: 0 0 18px !important; font-size: clamp(1.65rem,2.5vw,2rem) !important; }
        .st-key-admin_signin_card .st-key-teacher_login_email,
        .st-key-admin_signin_card .st-key-teacher_login_password,
        .st-key-admin_signin_card .st-key-toggle_teacher_password,
        .st-key-admin_signin_card .st-key-teacher_login_submit,
        .st-key-admin_signin_card .st-key-teacher_create_account { max-width: none !important; margin-left: 0 !important; margin-right: 0 !important; }
        .st-key-admin_signin_card .st-key-teacher_create_account button { background:#f5f5f3 !important; color:#1d1f2b !important; border-color:#f5f5f3 !important; }
        .st-key-admin_signin_card .st-key-teacher_create_account button * { color:#1d1f2b !important; }
        .st-key-teacher_login_email, .st-key-teacher_login_password,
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
            background: #f5f5f3 !important;
            border: 1px solid #dfe2ff !important;
        }
        .st-key-toggle_teacher_password button p {
            font-family: "Material Symbols Outlined" !important;
            font-size: 24px !important;
            font-variation-settings: "FILL" 0, "wght" 400, "GRAD" 0, "opsz" 24;
        }
        </style>
    """, unsafe_allow_html=True)
    st.markdown("""
        <div class="admin-signin-decorations" aria-hidden="true">
          <svg viewBox="0 0 100 100"><path d="M35 12H16v20M65 12h19v20M16 68v20h19M84 68v20H65M30 51l15 15 29-34"/></svg>
          <svg viewBox="0 0 100 100"><path d="M35 12H16v20M65 12h19v20M16 68v20h19M84 68v20H65M30 51l15 15 29-34"/></svg>
          <svg viewBox="0 0 100 100"><path d="M35 12H16v20M65 12h19v20M16 68v20h19M84 68v20H65M30 51l15 15 29-34"/></svg>
          <svg viewBox="0 0 100 100"><path d="M35 12H16v20M65 12h19v20M16 68v20h19M84 68v20H65M30 51l15 15 29-34"/></svg>
          <svg viewBox="0 0 100 100"><path d="M35 12H16v20M65 12h19v20M16 68v20h19M84 68v20H65M30 51l15 15 29-34"/></svg>
          <svg viewBox="0 0 100 100"><path d="M35 12H16v20M65 12h19v20M16 68v20h19M84 68v20H65M30 51l15 15 29-34"/></svg>
          <svg viewBox="0 0 100 100"><path d="M35 12H16v20M65 12h19v20M16 68v20h19M84 68v20H65M30 51l15 15 29-34"/></svg>
        </div>
    """, unsafe_allow_html=True)
    password_visible = st.session_state.get("show_teacher_password", False)
    with st.container(border=True, key="admin_signin_card"):
        st.subheader("Teacher sign in")
        teacher_email = st.text_input("Email address", key="teacher_login_email")
        if password_visible:
            st.markdown("<style>.st-key-admin_signin_card .st-key-teacher_login_password input { -webkit-text-security: none !important; }</style>", unsafe_allow_html=True)
        password_col, toggle_col = st.columns([1, 0.12], vertical_alignment="bottom", gap="small")
        with password_col:
            teacher_pass = st.text_input(
                "Password",
                type="default",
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

        if st.button('Sign in', type='primary', shortcut='control+enter', width="stretch", key='teacher_login_submit'):
            if login_teacher(teacher_email, teacher_pass):
                st.rerun()
            else:
                st.warning("Email address or password doesn't match. Please check your credentials and try again.")

        if st.button('Create an account', type="secondary", width="stretch", key='teacher_create_account'):
            st.session_state.teacher_login_type = 'register'



def register_teacher(teacher_email, teacher_name, teacher_pass, teacher_pass_confirm):
    if not teacher_email or not teacher_name or not teacher_pass or not teacher_pass_confirm:
        return False, "Please fill in all fields."
    if teacher_pass != teacher_pass_confirm:
        return False, "Passwords do not match. Please enter the same password in both fields."
    teacher_email = teacher_email.strip().lower()
    if "@" not in teacher_email or "." not in teacher_email.rsplit("@", 1)[-1]:
        return False, "Enter a valid email address."
    try:
        if check_teacher_exists(teacher_email):
            return False, "An account already uses this email address. Sign in or use another email."
        create_teacher(teacher_email, teacher_pass, teacher_name)
        return True, "Successfully Created! Login Now"
    except Exception as e:
        error_text = str(e)
        if "handshake" in error_text.lower() or "timed out" in error_text.lower():
            return False, "Supabase connection timed out. Check your internet connection and click Create account to retry."
        return False, f"Couldn't create the account: {error_text}"


def teacher_screen_register():
    portal_topbar("Teacher")
    register_password_visible = st.session_state.get("show_register_password", False)
    confirm_password_visible = st.session_state.get("show_confirm_password", False)
    st.markdown("""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Material+Symbols+Outlined');
        .admin-signin-decorations { position:fixed; inset:0; z-index:0; overflow:hidden; pointer-events:none; }
        .admin-signin-decorations svg { position:absolute; width:clamp(44px,7vw,92px); height:auto; fill:none; stroke:#c9cbed; stroke-width:5; stroke-linecap:round; stroke-linejoin:round; opacity:.82; animation:admin-float 7s ease-in-out infinite alternate; }
        .admin-signin-decorations svg:nth-child(1) { left:5%; top:22%; --tilt:-12deg; }
        .admin-signin-decorations svg:nth-child(2) { right:8%; top:16%; width:clamp(38px,5vw,68px); --tilt:11deg; animation-delay:-2s; }
        .admin-signin-decorations svg:nth-child(3) { left:10%; bottom:18%; width:clamp(30px,4vw,52px); --tilt:7deg; animation-delay:-4s; }
        .admin-signin-decorations svg:nth-child(4) { right:7%; bottom:17%; --tilt:-9deg; animation-delay:-1s; }
        .admin-signin-decorations svg:nth-child(5) { left:47%; bottom:8%; width:clamp(26px,3vw,42px); --tilt:15deg; animation-delay:-3s; }
        .admin-signin-decorations svg:nth-child(6) { left:31%; top:12%; width:clamp(24px,3.4vw,46px); --tilt:5deg; animation-delay:-5s; }
        .admin-signin-decorations svg:nth-child(7) { right:29%; bottom:12%; width:clamp(32px,4.2vw,58px); --tilt:-15deg; animation-delay:-2.8s; }
        @keyframes admin-float { from { transform:translate3d(0,-7px,0) rotate(var(--tilt)); } to { transform:translate3d(6px,10px,0) rotate(calc(var(--tilt) + 5deg)); } }
        .st-key-admin_register_card { position:relative !important; z-index:1 !important; max-width:560px !important; margin:clamp(14px,3vh,30px) auto 0 !important; padding:clamp(22px,2.2vw,30px) !important; background:#fff !important; border:0 !important; border-radius:22px !important; box-shadow:0 16px 46px rgba(29,31,43,.07) !important; }
        .st-key-admin_register_card h3 { margin:0 0 18px !important; font-size:clamp(1.65rem,2.5vw,2rem) !important; }
        .st-key-admin_register_card .st-key-teacher_register_email,
        .st-key-admin_register_card .st-key-teacher_register_name,
        .st-key-admin_register_card .st-key-register_teacher_password,
        .st-key-admin_register_card .st-key-confirm_teacher_password,
        .st-key-admin_register_card .st-key-toggle_register_password,
        .st-key-admin_register_card .st-key-toggle_confirm_password,
        .st-key-admin_register_card .st-key-teacher_register_submit,
        .st-key-admin_register_card .st-key-teacher_back_to_login { max-width:none !important; margin-left:0 !important; margin-right:0 !important; }
        .st-key-admin_register_card .st-key-register_teacher_password input,
        .st-key-admin_register_card .st-key-confirm_teacher_password input { -webkit-text-security:disc; }
        .st-key-admin_register_card .st-key-toggle_register_password button,
        .st-key-admin_register_card .st-key-toggle_confirm_password button {
            min-height: 48px !important; width: 48px !important; padding: 0 !important;
            border-radius: 12px !important; background: #f5f5f3 !important;
            border: 1px solid #dfe2ff !important;
        }
        .st-key-admin_register_card .st-key-toggle_register_password button p,
        .st-key-admin_register_card .st-key-toggle_confirm_password button p {
            font-family: "Material Symbols Outlined" !important; font-size: 24px !important;
            font-variation-settings: "FILL" 0, "wght" 400, "GRAD" 0, "opsz" 24;
        }
        .st-key-admin_register_card .st-key-teacher_back_to_login button { background:#f5f5f3 !important; color:#1d1f2b !important; border-color:#f5f5f3 !important; }
        </style>
    """, unsafe_allow_html=True)
    st.markdown("""
        <div class="admin-signin-decorations" aria-hidden="true">
          <svg viewBox="0 0 100 100"><path d="M35 12H16v20M65 12h19v20M16 68v20h19M84 68v20H65M30 51l15 15 29-34"/></svg>
          <svg viewBox="0 0 100 100"><path d="M35 12H16v20M65 12h19v20M16 68v20h19M84 68v20H65M30 51l15 15 29-34"/></svg>
          <svg viewBox="0 0 100 100"><path d="M35 12H16v20M65 12h19v20M16 68v20h19M84 68v20H65M30 51l15 15 29-34"/></svg>
          <svg viewBox="0 0 100 100"><path d="M35 12H16v20M65 12h19v20M16 68v20h19M84 68v20H65M30 51l15 15 29-34"/></svg>
          <svg viewBox="0 0 100 100"><path d="M35 12H16v20M65 12h19v20M16 68v20h19M84 68v20H65M30 51l15 15 29-34"/></svg>
          <svg viewBox="0 0 100 100"><path d="M35 12H16v20M65 12h19v20M16 68v20h19M84 68v20H65M30 51l15 15 29-34"/></svg>
          <svg viewBox="0 0 100 100"><path d="M35 12H16v20M65 12h19v20M16 68v20h19M84 68v20H65M30 51l15 15 29-34"/></svg>
        </div>
    """, unsafe_allow_html=True)
    with st.container(border=True, key="admin_register_card"):
        st.subheader("Create teacher account")
        teacher_email = st.text_input("Email address", key="teacher_register_email")
        teacher_name = st.text_input("Name", key="teacher_register_name")
        password_mismatch = st.session_state.get("admin_register_password_mismatch", False)

        pass_col, pass_eye_col = st.columns([1, 0.12], vertical_alignment="bottom", gap="small")
        with pass_col:
            if register_password_visible:
                st.markdown("<style>.st-key-admin_register_card .st-key-register_teacher_password input { -webkit-text-security:none !important; }</style>", unsafe_allow_html=True)
            teacher_pass = st.text_input("Password", type="default", key="register_teacher_password")
        with pass_eye_col:
            if st.button("visibility_off" if register_password_visible else "visibility", key="toggle_register_password", help="Hide password" if register_password_visible else "Show password", type="tertiary"):
                st.session_state.show_register_password = not register_password_visible
                st.rerun()

        confirm_col, confirm_eye_col = st.columns([1, 0.12], vertical_alignment="bottom", gap="small")
        with confirm_col:
            if confirm_password_visible:
                st.markdown("<style>.st-key-admin_register_card .st-key-confirm_teacher_password input { -webkit-text-security:none !important; }</style>", unsafe_allow_html=True)
            teacher_pass_confirm = st.text_input("Confirm password", type="default", key="confirm_teacher_password")
        with confirm_eye_col:
            if st.button("visibility_off" if confirm_password_visible else "visibility", key="toggle_confirm_password", help="Hide password" if confirm_password_visible else "Show password", type="tertiary"):
                st.session_state.show_confirm_password = not confirm_password_visible
                st.rerun()

        if password_mismatch and teacher_pass == teacher_pass_confirm and teacher_pass:
            st.session_state.admin_register_password_mismatch = False
            password_mismatch = False
        if password_mismatch:
            st.warning("Passwords do not match. Please enter the same password in both fields.")

        if st.button('Create account', type='primary', shortcut='control+enter', width="stretch", key='teacher_register_submit'):
            with st.spinner("Creating teacher account..."):
                success, message = register_teacher(
                    teacher_email, teacher_name, teacher_pass, teacher_pass_confirm
                )
            st.session_state.admin_register_password_mismatch = (
                not success and "password" in message.lower() and "match" in message.lower()
            )
            if success:
                st.session_state.admin_registered_name = teacher_name.strip()
                st.session_state.teacher_login_type = "login"
                st.rerun()
            else:
                if not st.session_state.admin_register_password_mismatch:
                    st.error(message)

        if st.button('Back to sign in', type="secondary", width="stretch", key='teacher_back_to_login'):
            st.session_state.teacher_login_type = 'login'
            st.rerun()

