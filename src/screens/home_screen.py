import streamlit as st
from src.ui.base_layout import style_base_layout, style_background_home
from src.components.header import header_home


def home_screen():
    style_background_home()
    style_base_layout()

    header_home()
    # Compact portal choice heading.
    st.markdown("""
        <div style="text-align:center; margin-bottom: 4px;">
            <p style="
                color: #aeb4c3;
                font-size: 1rem;
                font-family: 'DM Sans', sans-serif;
                margin: 0;
            ">Choose your portal</p>
        </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns(2, gap="large")

    with col1:
        st.markdown("""
            <div style="text-align:center; margin-bottom: 12px;">
                <div style="
                    background: #292d42;
                    border: 1px solid #484966;
                    border-radius: 20px;
                    padding: 12px 16px 10px;
                    margin-bottom: 16px;
                ">
                    <div style="font-size: 40px; margin-bottom: 10px; color: #aaa7e8;">✦</div>
                    <h3 style="
                        font-family: 'Syne', sans-serif;
                        font-size: 1.4rem;
                        font-weight: 700;
                        color: #e1e3eb;
                        margin: 0 0 8px 0;
                    ">I'm a Student</h3>
                    <p style="
                        color: #b0b6c6;
                        font-size: 0.875rem;
                        font-family: 'DM Sans', sans-serif;
                        margin: 0;
                        line-height: 1.6;
                    ">Login with face recognition, track your attendance across all enrolled subjects.</p>
                </div>
            </div>
        """, unsafe_allow_html=True)
        if st.button('Student Portal →', type='primary', use_container_width=True):
            st.session_state['login_type'] = 'student'
            st.rerun()

    with col2:
        st.markdown("""
            <div style="text-align:center; margin-bottom: 12px;">
                <div style="
                    background: #292d42;
                    border: 1px solid #484966;
                    border-radius: 20px;
                    padding: 12px 16px 10px;
                    margin-bottom: 16px;
                ">
                    <div style="font-size: 40px; margin-bottom: 10px; color: #aaa7e8;">◉</div>
                    <h3 style="
                        font-family: 'Syne', sans-serif;
                        font-size: 1.4rem;
                        font-weight: 700;
                        color: #e1e3eb;
                        margin: 0 0 8px 0;
                    ">I'm a Teacher</h3>
                    <p style="
                        color: #b0b6c6;
                        font-size: 0.875rem;
                        font-family: 'DM Sans', sans-serif;
                        margin: 0;
                        line-height: 1.6;
                    ">Take AI attendance with photos or voice, manage subjects and view records.</p>
                </div>
            </div>
        """, unsafe_allow_html=True)
        if st.button('Teacher Portal →', type='primary', use_container_width=True):
            st.session_state['login_type'] = 'teacher'
            st.rerun()

