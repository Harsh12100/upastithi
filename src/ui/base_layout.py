import streamlit as st


PAGE_BACKGROUND = "linear-gradient(145deg, #171a24 0%, #1c2030 58%, #22243a 100%)"


def style_background_home():
    st.markdown(f"""
        <style>
        .stApp {{ background: {PAGE_BACKGROUND} !important; min-height: 100vh; }}
        .stApp::before {{ content: none !important; }}
        .stApp div[data-testid="stColumn"] {{
            background: #202436 !important;
            border: 1px solid #343a50 !important;
            border-radius: 20px !important;
            box-shadow: 0 12px 34px rgba(5, 8, 18, .22) !important;
            padding: 1rem !important;
        }}
        </style>
    """, unsafe_allow_html=True)


def style_background_dashboard():
    st.markdown(f"""
        <style>
        .stApp {{ background: {PAGE_BACKGROUND} !important; min-height: 100vh; }}
        .stApp::before {{ content: none !important; }}
        </style>
    """, unsafe_allow_html=True)


def style_base_layout():
    st.markdown("""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;500;600;700;800&display=swap');
        @import url('https://fonts.googleapis.com/css2?family=DM+Sans:ital,opsz,wght@0,9..40,300;0,9..40,400;0,9..40,500;0,9..40,600;1,9..40,300&display=swap');

        #MainMenu, footer, header { visibility: hidden; }
        .block-container { max-width: min(100%, 1500px) !important; padding: 1rem clamp(20px, 3vw, 48px) 4.5rem !important; margin: 0 auto !important; }

        h1, h2, h3 { font-family: 'Syne', sans-serif !important; color: #e1e3eb !important; }
        h1 { font-weight: 800 !important; letter-spacing: -1px !important; }
        h2 { font-weight: 700 !important; }
        h3 { font-weight: 600 !important; }
        h4, p, span, label, div { font-family: 'DM Sans', sans-serif !important; color: #d1d5e0; }
        .stMarkdown p, .stCaption, .stText, label { color: #b0b6c6 !important; }

        .stTextInput input, .stSelectbox select, .stTextArea textarea {
            background: #252a3a !important; border: 1px solid #41485c !important;
            border-radius: 12px !important; color: #e0e3eb !important;
            font-family: 'DM Sans', sans-serif !important; padding: 12px 16px !important;
        }
        .stTextInput input::placeholder, .stTextArea textarea::placeholder { color: #8f97aa !important; }
        .stTextInput input:focus, .stTextArea textarea:focus {
            border-color: #8985dc !important; box-shadow: 0 0 0 3px rgba(137,133,220,.16) !important;
        }
        .stTextInput label, .stSelectbox label { color: #c0c5d1 !important; font-size: .9rem !important; font-weight: 600 !important; }

        button[kind="primary"], button[kind="primaryFormSubmit"] {
            background: #7774cf !important; color: #f0eff8 !important; border: 1px solid #8985dc !important;
            border-radius: 12px !important; padding: 12px 20px !important; font-weight: 600 !important;
            box-shadow: 0 4px 14px rgba(91, 87, 170, .24) !important;
        }
        button[kind="primary"] *, button[kind="primaryFormSubmit"] * { color: #f0eff8 !important; }
        button[kind="primary"]:hover { background: #8581da !important; border-color: #9a96e8 !important; }
        button[kind="secondary"] { background: #282d3e !important; color: #d5d9e3 !important; border: 1px solid #454c61 !important; border-radius: 12px !important; }
        button[kind="secondary"] * { color: #d5d9e3 !important; }
        button[kind="tertiary"] { background: transparent !important; color: #aaa7e8 !important; border: 1px solid transparent !important; border-radius: 10px !important; }
        button[kind="tertiary"]:hover { background: #292b43 !important; }

        div[data-testid="stToggle"] [role="switch"][aria-checked="true"] { background-color: #7774cf !important; }
        div[data-testid="stCameraInput"] button { background: #7774cf !important; color: #f0eff8 !important; border-color: #8985dc !important; }
        div[data-testid="stCameraInput"] button * { color: #f0eff8 !important; }
        .st-key-teacher_login_submit, .st-key-teacher_create_account,
        .st-key-teacher_register_submit, .st-key-teacher_back_to_login { max-width: 520px !important; margin-left: auto !important; margin-right: auto !important; }
        div[data-testid="stContainer"] { background: #202436 !important; border: 1px solid #343a50 !important; border-radius: 18px !important; }
        hr { border-color: #363b4e !important; margin: 1.25rem 0 !important; }
        .stDataFrame { border-radius: 14px; overflow: hidden; border: 1px solid #373d52; }
        .stAlert { border-radius: 12px !important; border: 1px solid #3d4357 !important; }
        .stSpinner { color: #aaa7e8 !important; }
        ::-webkit-scrollbar { width: 7px; }
        ::-webkit-scrollbar-thumb { background: #4a5065; border-radius: 5px; }
        </style>
    """, unsafe_allow_html=True)
