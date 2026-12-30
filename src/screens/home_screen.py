import streamlit as st
from src.ui.base_layout import style_base_layout, style_background_home
from src.components.header import header_home


def home_screen():
    style_background_home()
    style_base_layout()

    header_home()
    st.markdown("""
        <div class="home-hero">
            <div class="hero-copy"><span class="eyebrow glossary-term" tabindex="0" aria-label="उपस्थिति means Attendance">उपस्थिति<span class="glossary-popup" role="tooltip"><strong>उपस्थिति (Upasthiti)</strong>A Hindi word for <b>attendance</b>—the act of being present.</span></span><div class="hero-title">Present,<br>at a glance.</div><p>Sign in with your face or voice and keep track of attendance.</p></div>
            <div class="hero-mark-wrap"><div class="hero-mark"><span>✓</span></div></div>
        </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns(2, gap="medium")

    with col1:
        with st.container(key="portal_card_student"):
            st.markdown("""
            <div class="portal-card-copy">
                    <h3 style="
                    font-family: 'Onest', sans-serif;
                        font-size: 1.55rem;
                        font-weight: 700;
                    color: #1d1f2b;
                        margin: 0 0 12px 0;
                    ">Student</h3>
                    <p style="
                    color: #555a6e;
                        font-size: 1rem;
                    font-family: 'Onest', sans-serif;
                        margin: 0 0 18px;
                        line-height: 1.6;
                    ">Use face or voice attendance and check your enrolled subjects.</p>
            </div>
        """, unsafe_allow_html=True)
            if st.button('Continue as student', type='primary', width='stretch', key='continue_member'):
                st.session_state['login_type'] = 'student'
                st.rerun()

    with col2:
        with st.container(key="portal_card_teacher"):
            st.markdown("""
            <div class="portal-card-copy">
                    <h3 style="
                    font-family: 'Onest', sans-serif;
                        font-size: 1.55rem;
                        font-weight: 700;
                    color: #1d1f2b;
                        margin: 0 0 12px 0;
                    ">Teacher</h3>
                    <p style="
                    color: #555a6e;
                        font-size: 1rem;
                    font-family: 'Onest', sans-serif;
                        margin: 0 0 18px;
                        line-height: 1.6;
                    ">Manage attendance, students, subjects, and records with AI tools.</p>
            </div>
        """, unsafe_allow_html=True)
            if st.button('Continue as teacher', type='primary', width='stretch', key='continue_admin'):
                st.session_state['login_type'] = 'teacher'
                st.rerun()
