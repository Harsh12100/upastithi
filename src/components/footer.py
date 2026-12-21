import streamlit as st


def footer_dashboard():
    st.markdown("""
        <div style="
            margin-top: 48px;
            padding: 20px;
            text-align: center;
            border-top: 1px solid #363b4e;
        ">
            <p style="
                color: #969daf;
                font-size: 0.8rem;
                font-family: 'DM Sans', sans-serif;
                margin: 0;
            ">© 2026 Upastithi — AI Attendance System</p>
        </div>
    """, unsafe_allow_html=True)
