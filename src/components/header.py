import streamlit as st


def header_home():
    st.markdown("""
        <div class="brand-lockup">
            <div class="brand-icon"><span>✓</span></div>
            <div><strong>Upasthiti</strong><small>उपस्थिति</small></div>
        </div>
    """, unsafe_allow_html=True)


def header_dashboard(show_subtitle=True):
    subtitle = "<small>AI Attendance</small>" if show_subtitle else ""
    st.markdown("""
        <div class="brand-lockup">
            <div class="brand-icon"><span>✓</span></div>
            <div><strong>Upasthiti</strong>{subtitle}</div>
        </div>
    """.format(subtitle=subtitle), unsafe_allow_html=True)


def portal_topbar(portal_name, back_shortcut="control+backspace", show_subtitle=True):
    brand_col, spacer_col, nav_col = st.columns([1.4, 4, 1.1], vertical_alignment="center")
    with brand_col:
        st.markdown("""
            <style>
            [data-testid='column']:has(.st-key-portal_home_member), [data-testid='column']:has(.st-key-portal_home_admin) { position:relative !important; }
            .st-key-portal_home_member, .st-key-portal_home_admin { position:absolute !important; inset:0 auto auto 0 !important; width:100% !important; height:70px !important; z-index:10 !important; }
            .st-key-portal_home_member button, .st-key-portal_home_admin button { width:100% !important; height:70px !important; opacity:0 !important; padding:0 !important; border:0 !important; }
            </style>
        """, unsafe_allow_html=True)
        header_dashboard(show_subtitle=show_subtitle)
        if st.button(" ", type="tertiary", key=f"portal_home_{portal_name.lower()}"):
            st.session_state["login_type"] = None
            st.session_state["student_register_mode"] = False
            for key in ("verified_face_image", "student_registration_name", "face_liveness_reference", "student_registration_liveness_reference"):
                st.session_state.pop(key, None)
            st.rerun()
    with nav_col:
        registration_step = portal_name in ("Student", "Member") and (
            st.session_state.get("student_register_mode", False)
            or st.session_state.get("verified_face_image") is not None
        )
        button_label = "← Back"
        back_button_args = {"type": "secondary", "key": "loginbackbtn", "width": "stretch"}
        if back_shortcut:
            back_button_args["shortcut"] = back_shortcut
        if st.button(button_label, **back_button_args):
            if registration_step:
                st.session_state["student_register_mode"] = False
                for key in ("verified_face_image", "student_registration_name", "face_liveness_reference", "student_registration_liveness_reference"):
                    st.session_state.pop(key, None)
                st.session_state["face_capture_attempt"] = st.session_state.get("face_capture_attempt", 0) + 1
            elif portal_name in ("Admin", "Teacher") and st.session_state.get("teacher_login_type") == "register":
                st.session_state["teacher_login_type"] = "login"
            elif portal_name in ("Student", "Member") and st.session_state.get("face_liveness_reference") is not None:
                st.session_state.pop("face_liveness_reference", None)
                st.session_state["face_capture_attempt"] = st.session_state.get("face_capture_attempt", 0) + 1
            else:
                st.session_state["login_type"] = None
            st.rerun()
