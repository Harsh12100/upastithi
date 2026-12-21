import streamlit as st


def header_home():
    st.markdown("""
        <div style="display:flex; flex-direction:column; align-items:center; justify-content:center; margin-bottom:12px; margin-top:4px;">
            <div style="
                background: #7774cf;
                width: 48px; height: 48px;
                border-radius: 20px;
                display: flex; align-items: center; justify-content: center;
                font-size: 24px;
                box-shadow: 0 6px 18px rgba(91,87,170,0.24);
                margin-bottom: 8px;
            ">✦</div>
            <h1 style="
                font-family: 'Syne', sans-serif !important;
                font-size: 2.2rem !important;
                font-weight: 800 !important;
                color: #e1e3eb !important;
                letter-spacing: -1px;
                margin: 0;
                text-align: center;
            ">Upastithi</h1>
            <p style="
                color: #aeb4c3;
                font-size: 0.95rem;
                margin-top: 6px;
                font-family: 'DM Sans', sans-serif;
                text-align: center;
            ">AI-Powered Attendance System</p>
        </div>
    """, unsafe_allow_html=True)


def header_dashboard():
    st.markdown("""
        <div style="display:flex; align-items:center; gap:12px;">
            <div style="
                background: #7774cf;
                width: 48px; height: 48px;
                border-radius: 14px;
                display: flex; align-items: center; justify-content: center;
                font-size: 24px;
                box-shadow: 0 4px 12px rgba(91,87,170,0.24);
                flex-shrink: 0;
            ">✦</div>
            <div>
                <h2 style="
                    font-family: 'Syne', sans-serif !important;
                    font-size: 1.4rem !important;
                    font-weight: 800 !important;
                    color: #e1e3eb !important;
                    letter-spacing: -0.5px;
                    margin: 0;
                    line-height: 1;
                ">Upastithi</h2>
                <p style="
                    color: #aeb4c3;
                    font-size: 0.75rem;
                    margin: 2px 0 0 0;
                    font-family: 'DM Sans', sans-serif;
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
