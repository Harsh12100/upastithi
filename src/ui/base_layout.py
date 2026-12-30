import streamlit as st


def style_background_home():
    style_background_dashboard()


def style_background_dashboard():
    st.markdown("""
        <style>
        .stApp { background: #faf9f5 !important; min-height: 100vh; color: #1d1f2b; }
        .stApp::before { content: none !important; }
        </style>
    """, unsafe_allow_html=True)


def style_base_layout():
    st.markdown("""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Onest:wght@400;500;600;700;800&family=Playfair+Display:wght@600;700;800&display=swap');
        #MainMenu, footer, header { visibility: hidden; }
        .block-container { max-width: 1500px !important; padding: clamp(16px,2.5vh,30px) clamp(22px,3vw,52px) 18px !important; margin: 0 auto !important; }
        .block-container > div[data-testid="stVerticalBlock"] { min-height:calc(100vh - 48px) !important; box-sizing:border-box !important; display:flex !important; flex-direction:column !important; }
        div[data-testid="stElementContainer"]:has(.app-footer) { margin-top:auto !important; }
        h1, h2, h3, h4, p, span, label, div, button { font-family: 'Onest', sans-serif !important; }
        h1, h2, h3 { color: #1d1f2b !important; letter-spacing: -.035em !important; }
        h1 { font-weight: 700 !important; } h2, h3 { font-weight: 600 !important; }
        p, label, .stCaption { color: #555a6e !important; }
        .stTextInput input, .stSelectbox [data-baseweb="select"], .stTextArea textarea {
            background: #fff !important; border: 1px solid #dfe2ff !important; border-radius: 12px !important;
            color: #1d1f2b !important; font-family: 'Onest', sans-serif !important;
        }
        button[kind="primary"], button[kind="primaryFormSubmit"] {
            background: #3f4fc0 !important; color: white !important; border: 1px solid #3f4fc0 !important;
            border-radius: 12px !important; font-weight: 600 !important; transition: transform .18s ease, box-shadow .18s ease, background .18s ease !important;
            box-shadow: 0 5px 14px rgba(63,79,192,.16) !important;
        }
        button[kind="primary"] *, button[kind="primaryFormSubmit"] * { color: white !important; }
        button[kind="primary"]:hover { background: #2f3da8 !important; transform: translateY(-1px); box-shadow: 0 8px 18px rgba(63,79,192,.24) !important; }
        button[kind="secondary"] { background: #fff !important; color: #2f3da8 !important; border: 1px solid #dfe2ff !important; border-radius: 12px !important; transition: all .18s ease !important; }
        button[kind="secondary"] * { color: #2f3da8 !important; }
        button[kind="tertiary"] { color: #3f4fc0 !important; border-radius: 10px !important; transition: background .18s ease !important; }
        button[kind="tertiary"]:hover { background: #e8ebff !important; }
        div[data-testid="stVerticalBlockBorderWrapper"] { background: #fff !important; border: 1px solid #e6e5df !important; border-radius: 20px !important; }
        .subject-choice { background:#f5f5f3; border-radius:12px; padding:12px; margin:8px 0; color:#1d1f2b; transition:background .18s ease, transform .18s ease; }
        .subject-choice:hover { transform:translateY(-1px); }
        .subject-choice.active { background:#e8ebff; }
        .subject-choice b, .subject-choice small { display:block; color:#1d1f2b; }
        .subject-choice small { color:#555a6e; margin-top:3px; }
        .preview-placeholder { height:280px; display:flex; flex-direction:column; align-items:center; justify-content:center; gap:12px; color:#e8ebff; background:linear-gradient(145deg,#4f5fc9,#3f4fc0); border-radius:16px; margin:12px 0; }
        .preview-placeholder span { font-size:64px; color:#dfe2ff; }
        .preview-placeholder small { color:white; }
        .st-key-attendance_preview_panel { height:300px; margin:8px 0 12px; padding:12px; box-sizing:border-box; border-radius:16px; background:#4b5bc7; display:flex; align-items:center; justify-content:center; overflow:hidden; }
        .st-key-attendance_preview_panel > div { width:100%; }
        .attendance-face-icons { width:100%; display:flex; align-items:center; justify-content:center; gap:14px; color:#e5e8ff; }
        .attendance-face-icon { width:78px; height:82px; position:relative; display:block; border:2px solid #cbd1ff; border-radius:13px; }
        .attendance-face-icon::before { content:''; position:absolute; width:25px; height:25px; left:50%; top:14px; transform:translateX(-50%); border-radius:50%; background:#dfe2ff; }
        .attendance-face-icon::after { content:''; position:absolute; width:46px; height:27px; left:50%; bottom:12px; transform:translateX(-50%); border-radius:26px 26px 5px 5px; background:#dfe2ff; }
        .attendance-review-row { display:flex; align-items:center; justify-content:space-between; gap:12px; padding:10px 0; border-bottom:1px solid #ececf1; color:#1d1f2b; }
        .attendance-review-row b { font-size:.88rem; }
        .st-key-attendance_run_analysis button { background:#1d1f2b !important; border-color:#1d1f2b !important; }
        .st-key-attendance_run_analysis button * { color:#fff !important; }
        .st-key-attendance_review_panel { background:#fff !important; border-color:#e6e5df !important; color:#1d1f2b !important; }
        .st-key-attendance_review_panel [data-testid="stVerticalBlock"] { height:100% !important; display:flex !important; flex-direction:column !important; }
        .st-key-attendance_review_panel p, .st-key-attendance_review_panel span, .st-key-attendance_review_panel label, .st-key-attendance_review_panel div { color:#555a6e; }
        .st-key-attendance_review_panel .attendance-review-row { border-color:#ececf1; }
        .st-key-attendance_review_panel [data-testid="stElementContainer"]:has(button[kind="primary"]) { margin-top:auto !important; }
        .st-key-attendance_review_panel button:disabled { background:#e8e9ef !important; border-color:#e8e9ef !important; opacity:1 !important; cursor:not-allowed !important; box-shadow:none !important; }
        .st-key-attendance_review_panel button:disabled * { color:#777eaa !important; }
        .st-key-attendance_subject_list details { margin:7px 0; border:1px solid #e4e5ef; border-radius:12px; background:#f5f5f3; overflow:hidden; }
        .st-key-attendance_subject_list details[open] { background:#e8ebff; border-color:#cfd4ff; }
        .st-key-attendance_subject_list details summary { display:flex; align-items:center; justify-content:space-between; padding:12px 14px; color:#1d1f2b; font-weight:650; list-style:none; }
        .st-key-attendance_subject_list details summary::-webkit-details-marker { display:none; }
        .st-key-attendance_subject_list details summary svg, .st-key-attendance_subject_list details summary [data-testid="stIconMaterial"] { display:none !important; }
        .st-key-attendance_subject_list details summary::after { content:'⌄'; color:#596078; font:700 1.1rem/1 'Onest',sans-serif; }
        .st-key-attendance_subject_list details[open] summary { color:#3444ad; }
        .st-key-attendance_subject_list details[open] summary::after { content:'⌃'; color:#3444ad; }
        .st-key-attendance_subject_list details > div { padding:0 14px 12px; }
        .review-placeholder { min-height:215px; padding:16px 0; color:#555a6e; }
        .review-empty { min-height:250px; display:flex; align-items:center; justify-content:center; padding:16px; box-sizing:border-box; text-align:center; color:#777e8f; line-height:1.5; }
        .brand-lockup { display:flex; align-items:center; gap:12px; margin:2px 0 20px; color:#1d1f2b; }
        .brand-icon { position:relative; width:54px; height:54px; flex:none; border-radius:12px; background:#3f4fc0; color:white; display:grid; place-items:center; font-size:25px; font-weight:700; box-shadow:0 4px 12px rgba(63,79,192,.2); }
        .brand-icon::before { content:''; position:absolute; inset:10px; border:2.5px solid #dfe2ff; border-radius:7px; }
        .brand-icon span { position:relative; z-index:1; line-height:1; }
        .brand-lockup strong { display:block; font:700 2rem/1 'Playfair Display',Georgia,serif; color:#1d1f2b; }
        .brand-lockup small { display:block; font-size:.9rem; color:#555a6e; margin-top:4px; }
        .home-hero { position:relative; overflow:hidden; display:grid; grid-template-columns:1fr 1fr; align-items:center; min-height:clamp(250px,39vh,390px); padding:4px 0 20px; }
        .hero-copy .eyebrow { display:inline-block; position:relative; top:5px; color:#3f4fc0; font-weight:700; font-size:1.2rem; animation:hero-fade-in .55s .08s both; }
        .hero-copy .glossary-term { position:relative; z-index:20; display:inline-block; cursor:zoom-in; outline:none; }
        .hero-copy .glossary-popup { position:absolute; z-index:30; left:calc(100% + 24px); top:50%; bottom:auto; width:min(440px,calc(100vw - 36px)); box-sizing:border-box; padding:16px 18px; border:1px solid #e2e3f1; border-radius:16px; background:#fff; color:#555a6e; box-shadow:0 16px 40px rgba(29,31,43,.16); font:400 .96rem/1.5 'Onest',sans-serif; opacity:0; visibility:hidden; transform:translateY(-50%) scale(.98); transform-origin:left center; transition:opacity .18s ease,transform .18s ease,visibility .18s; pointer-events:none; }
        .hero-copy .glossary-popup strong { display:block; color:#1d1f2b; font-size:1.05rem; margin-bottom:4px; }
        .hero-copy .glossary-term:hover .glossary-popup, .hero-copy .glossary-term:focus .glossary-popup { opacity:1; visibility:visible; transform:translateY(-50%) scale(1); }
        .hero-copy .hero-title { position:relative; font-family:'Playfair Display',Georgia,'Times New Roman',serif !important; font-size:clamp(3.1rem,5.2vw,5.4rem) !important; font-weight:700 !important; letter-spacing:-.045em !important; line-height:1.02 !important; margin:14px 0 30px !important; color:#1d1f2b !important; animation:hero-fade-in .65s .16s both; }
        .hero-copy .hero-title::after { content:''; position:absolute; left:2px; bottom:-17px; width:72%; height:4px; border-radius:999px; background:linear-gradient(90deg,#3f4fc0,#8d79ee,rgba(141,121,238,0)); transform:scaleX(0); transform-origin:left center; animation:hero-underline .85s .75s cubic-bezier(.2,.75,.25,1) forwards; }
        .hero-copy p { font-size:clamp(1rem,1.3vw,1.25rem); animation:hero-fade-in .6s .32s both; }
        .hero-mark-wrap { display:grid; place-items:center; }
        .hero-mark { position:relative; overflow:hidden; width:clamp(150px,18vw,230px); aspect-ratio:1; border-radius:27%; display:grid; place-items:center; background:#3f4fc0; color:white; font-size:clamp(5.5rem,9vw,7.5rem); line-height:1; box-shadow:0 0 0 8px #faf9f5,0 0 0 11px #aeb6ec,0 0 0 23px #faf9f5,0 0 0 25px #e7e7f0; animation:mark-arrive .9s cubic-bezier(.2,.8,.2,1) both; }
        .hero-mark span { position:relative; z-index:2; display:block; color:#fff; animation:check-arrive .85s .25s cubic-bezier(.18,.8,.25,1.2) both; }
        .hero-mark::after { content:''; position:absolute; z-index:3; left:17%; right:17%; top:10%; height:4px; border-radius:4px; background:#cbd1ff; box-shadow:0 0 12px rgba(255,255,255,.75); animation:scan-sweep 2.7s ease-in-out .6s infinite alternate; }
        .hero-copy, .hero-mark-wrap { position:relative; z-index:1; }
        @keyframes mark-arrive { from { opacity:0; transform:scale(.84) rotate(-4deg); } to { opacity:1; transform:scale(1) rotate(0); } }
        @keyframes check-arrive { 0% { opacity:0; transform:scale(.25) rotate(-20deg); } 65% { opacity:1; transform:scale(1.12) rotate(4deg); } 100% { transform:scale(1) rotate(0); } }
        @keyframes scan-sweep { from { top:15%; opacity:.25; } 20% { opacity:.9; } to { top:82%; opacity:.3; } }
        @keyframes hero-fade-in { from { opacity:0; } to { opacity:1; } }
        @keyframes hero-underline { to { transform:scaleX(1); } }
        @keyframes portal-card-arrive { from { opacity:0; } to { opacity:1; } }
        .st-key-portal_card_student, .st-key-portal_card_teacher { position:relative; background:#fff !important; border:1px solid #f0efeb !important; border-radius:24px !important; box-sizing:border-box !important; height:clamp(250px,29vh,300px) !important; min-height:clamp(250px,29vh,300px) !important; padding:clamp(22px,2.2vw,34px) !important; opacity:0; animation:portal-card-arrive .55s ease forwards; transition:transform .25s ease,box-shadow .25s ease,border-color .25s ease; }
        .st-key-portal_card_student:hover, .st-key-portal_card_teacher:hover { transform:translateY(-4px); border-color:#dedaff !important; box-shadow:0 16px 38px rgba(63,79,192,.11); }
        .st-key-portal_card_student [data-testid="stVerticalBlock"], .st-key-portal_card_teacher [data-testid="stVerticalBlock"] { height:100%; display:flex; flex-direction:column; }
        .st-key-portal_card_student [data-testid="stElementContainer"]:has(button), .st-key-portal_card_teacher [data-testid="stElementContainer"]:has(button) { margin-top:auto !important; }
        .portal-card-copy { padding-bottom:18px; }
        .portal-card-copy h3 { font-size:1.55rem; font-weight:700; color:#1d1f2b; margin:0 0 12px; }
        .portal-card-copy p { color:#555a6e; font-size:1rem; margin:0; line-height:1.55; }
        .st-key-continue_member button, .st-key-continue_admin button { height:52px !important; min-height:52px !important; }
        .st-key-teacher_login_email, .st-key-teacher_login_password, .st-key-teacher_register_email, .st-key-teacher_register_name, .st-key-register_teacher_password, .st-key-confirm_teacher_password { max-width:520px; margin-left:auto; margin-right:auto; }
        @media (max-height:760px) and (min-width:701px) { .brand-lockup { margin-bottom:8px; } .home-hero { min-height:230px; padding:0 0 12px; } .hero-copy .hero-title { font-size:3.4rem !important; } .hero-mark { width:160px; font-size:5.5rem; } .portal-card { height:160px; min-height:160px; padding:20px; } }
        @media (max-width:700px) { .block-container { padding:14px 18px 24px !important; } .brand-lockup { margin-bottom:10px; } .home-hero { grid-template-columns:1fr; min-height:240px; padding:12px 0 24px; } .hero-mark-wrap { display:none; } .hero-copy .hero-title { font-size:3.5rem !important; } .portal-card { height:160px; min-height:160px; padding:20px; } }
        div[data-testid="stCameraInput"] { background: #fff !important; border: 1px solid #dfe2ff !important; border-radius: 22px !important; }
        div[data-testid="stCameraInput"] video { border-radius: 16px !important; }
        div[data-testid="stCameraInput"] button { background: #3f4fc0 !important; color: white !important; }
        div[data-testid="stCameraInput"] button * { color: white !important; }
        hr { border-color: #e7e5df !important; }
        .stDataFrame { border-radius: 14px; overflow: hidden; border: 1px solid #e6e5df; }
        .stAlert { border-radius: 12px !important; }
        .stSpinner { color: #3f4fc0 !important; }
        @keyframes rise-in { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: translateY(0); } }
        .stMarkdown, .stButton, [data-testid="stVerticalBlock"] > div { animation: rise-in .42s ease both; }
        @keyframes teacher-tab-slide-in { from { opacity: 0; transform: translateX(24px); } to { opacity: 1; transform: translateX(0); } }
        [class*="st-key-teacher_tab_content_"] { animation: teacher-tab-slide-in .3s cubic-bezier(.2,.75,.25,1) both !important; }
        [class*="st-key-teacher_tab_content_"] [data-testid="stVerticalBlock"] > div { animation: none !important; }
        @media (prefers-reduced-motion: reduce) { *, *::before, *::after { animation-duration: .01ms !important; transition-duration: .01ms !important; } }
        </style>
    """, unsafe_allow_html=True)
