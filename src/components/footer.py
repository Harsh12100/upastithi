import streamlit as st


def footer_dashboard():
    st.markdown("""
        <div class="app-footer" style="
            padding: 20px;
            text-align: center;
            border-top: 1px solid #e7e5df;
        ">
            <p style="
                color: #777b88;
                font-size: 0.8rem;
                font-family: 'Onest', sans-serif;
                margin: 0;
            ">© 2026 Upasthiti — AI Attendance System</p>
        </div>
    """, unsafe_allow_html=True)
