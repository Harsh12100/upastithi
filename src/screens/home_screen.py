import streamlit as st
from src.ui.base_layout import style_background_home, style_base_layout
from src.components.header import header_home


def _portal_card(emoji, title, description):
    return f"""
        <div style="
            background: linear-gradient(160deg, rgba(255,255,255,0.95) 0%, rgba(244,246,255,0.9) 100%);
            border: 1px solid var(--upa-border);
            border-radius: 20px;
            padding: 20px 18px 16px;
            margin-bottom: 16px;
            box-shadow: var(--upa-shadow-sm);
            text-align: center;
        ">
            <div style="
                width: 56px; height: 56px;
                margin: 0 auto 12px;
                border-radius: 18px;
                background: linear-gradient(135deg, #EEF0FE 0%, #E3E7FD 100%);
                border: 1px solid var(--upa-indigo-border);
                display: flex; align-items: center; justify-content: center;
                font-size: 26px;
            ">{emoji}</div>
            <h3 style="
                font-family: 'Sora', sans-serif;
                font-size: 1.3rem;
                font-weight: 700;
                color: var(--upa-text);
                margin: 0 0 8px 0;
                letter-spacing: -0.4px;
            ">{title}</h3>
            <p style="
                color: var(--upa-text-2);
                font-size: 0.9rem;
                font-family: 'Inter', sans-serif;
                margin: 0;
                line-height: 1.6;
            ">{description}</p>
        </div>
    """


def home_screen():
    style_background_home()
    style_base_layout()

    header_home()

    st.markdown("""
        <div style="text-align:center; margin-bottom: 20px;">
            <p style="
                color: var(--upa-text-2);
                font-size: 0.95rem;
                font-family: 'Inter', sans-serif;
                margin: 0;
                letter-spacing: 0.01em;
            ">Choose your portal to continue</p>
        </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns(2, gap="large")

    with col1:
        st.markdown(_portal_card(
            "🎓",
            "I'm a Student",
            "Sign in with face recognition, track your attendance across all enrolled subjects."
        ), unsafe_allow_html=True)
        if st.button('Student Portal →', type='primary', use_container_width=True):
            st.session_state['login_type'] = 'student'
            st.rerun()

    with col2:
        st.markdown(_portal_card(
            "📚",
            "I'm a Teacher",
            "Take AI attendance with photos or voice, manage subjects and view records."
        ), unsafe_allow_html=True)
        if st.button('Teacher Portal →', type='primary', use_container_width=True):
            st.session_state['login_type'] = 'teacher'
            st.rerun()

    st.markdown(f"""
        <div style="
            margin-top: 28px;
            display: flex; justify-content: center; gap: 12px; flex-wrap: wrap;
        ">
            <div style="
                background: rgba(255,255,255,0.75);
                border: 1px solid var(--upa-border);
                border-radius: 14px;
                padding: 10px 18px;
                font-family: 'Inter', sans-serif;
                font-size: 0.8rem;
                color: var(--upa-text-2);
                box-shadow: var(--upa-shadow-sm);
            ">🤖 AI face + voice recognition</div>
            <div style="
                background: rgba(255,255,255,0.75);
                border: 1px solid var(--upa-border);
                border-radius: 14px;
                padding: 10px 18px;
                font-family: 'Inter', sans-serif;
                font-size: 0.8rem;
                color: var(--upa-text-2);
                box-shadow: var(--upa-shadow-sm);
            ">⚡ Attendance in seconds</div>
            <div style="
                background: rgba(255,255,255,0.75);
                border: 1px solid var(--upa-border);
                border-radius: 14px;
                padding: 10px 18px;
                font-family: 'Inter', sans-serif;
                font-size: 0.8rem;
                color: var(--upa-text-2);
                box-shadow: var(--upa-shadow-sm);
            ">🔐 Secure cloud records</div>
        </div>
    """, unsafe_allow_html=True)
