import streamlit as st


def footer_dashboard():
    st.markdown("""
        <div style="
            margin-top: 56px;
            padding: 24px 20px;
            text-align: center;
            border-top: 1px solid var(--upa-border);
        ">
            <p style="
                color: var(--upa-text-3);
                font-size: 0.8rem;
                font-family: 'Inter', sans-serif;
                margin: 0;
                letter-spacing: 0.02em;
            ">© 2026 Upastithi — AI Attendance System</p>
        </div>
    """, unsafe_allow_html=True)
