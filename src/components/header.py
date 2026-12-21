import streamlit as st


def header_home():
    st.markdown("""
        <div style="
            display:flex; flex-direction: column;
            align-items: center; justify-content: center;
            margin-bottom: 20px; margin-top: 8px;
            animation: upa-fade-up 0.6s var(--upa-ease) both;
        ">
            <div style="
                background: linear-gradient(135deg, #4F46E5 0%, #4338CA 100%);
                width: 56px; height: 56px;
                border-radius: 20px;
                display: flex; align-items: center; justify-content: center;
                font-size: 26px;
                color: #FFFFFF;
                box-shadow: 0 8px 22px rgba(79, 70, 229, 0.32);
                margin-bottom: 14px;
                animation: upa-pulse-ring 2.6s ease-out infinite;
            ">✦</div>
            <h1 style="
                font-family: 'Sora', sans-serif !important;
                font-size: 2.6rem !important;
                font-weight: 800 !important;
                color: var(--upa-text) !important;
                letter-spacing: -1.5px;
                margin: 0;
                text-align: center;
            ">Upastithi</h1>
            <p style="
                color: var(--upa-text-2);
                font-size: 1rem;
                margin-top: 8px;
                font-family: 'Inter', sans-serif;
                text-align: center;
                letter-spacing: 0.01em;
            ">AI-Powered Attendance, reimagined</p>
        </div>
    """, unsafe_allow_html=True)


def header_dashboard():
    st.markdown("""
        <div style="display:flex; align-items:center; gap:12px;">
            <div style="
                background: linear-gradient(135deg, #4F46E5 0%, #4338CA 100%);
                width: 46px; height: 46px;
                border-radius: 14px;
                display: flex; align-items: center; justify-content: center;
                font-size: 22px;
                color: #FFFFFF;
                box-shadow: 0 4px 14px rgba(79, 70, 229, 0.30);
                flex-shrink: 0;
            ">✦</div>
            <div>
                <h2 style="
                    font-family: 'Sora', sans-serif !important;
                    font-size: 1.35rem !important;
                    font-weight: 700 !important;
                    color: var(--upa-text) !important;
                    letter-spacing: -0.6px;
                    margin: 0;
                    line-height: 1.1;
                ">Upastithi</h2>
                <p style="
                    color: var(--upa-text-3);
                    font-size: 0.75rem;
                    margin: 3px 0 0 0;
                    font-family: 'Inter', sans-serif;
                    letter-spacing: 0.02em;
                ">AI Attendance</p>
            </div>
        </div>
    """, unsafe_allow_html=True)


def portal_topbar(portal_name):
    nav_col, brand_col = st.columns([1, 3], vertical_alignment="center")
    with nav_col:
        if st.button("← Home", type="secondary", key="loginbackbtn", shortcut="control+backspace"):
            st.session_state["login_type"] = None
            st.rerun()
    with brand_col:
        header_dashboard()
        st.caption(f"{portal_name} portal")
