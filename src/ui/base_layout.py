import streamlit as st


# ---------------------------------------------------------------------------
# Shared animation keyframes + design tokens (injected on every screen)
# ---------------------------------------------------------------------------

_ANIMATIONS_CSS = """
    @keyframes upa-fade-up {
        from { opacity: 0; transform: translateY(18px); }
        to   { opacity: 1; transform: translateY(0); }
    }
    @keyframes upa-fade-in {
        from { opacity: 0; }
        to   { opacity: 1; }
    }
    @keyframes upa-float {
        0%, 100% { transform: translate3d(0, 0, 0) scale(1); }
        50%      { transform: translate3d(0, -18px, 0) scale(1.04); }
    }
    @keyframes upa-drift {
        0%, 100% { transform: translate3d(0, 0, 0); }
        33%      { transform: translate3d(14px, -10px, 0); }
        66%      { transform: translate3d(-10px, 8px, 0); }
    }
    @keyframes upa-gradient-pan {
        0%   { background-position: 0% 50%; }
        50%  { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }
    @keyframes upa-shimmer {
        from { background-position: -400px 0; }
        to   { background-position: 400px 0; }
    }
    @keyframes upa-pulse-ring {
        0%   { box-shadow: 0 0 0 0 rgba(79, 70, 229, 0.18); }
        70%  { box-shadow: 0 0 0 14px rgba(79, 70, 229, 0); }
        100% { box-shadow: 0 0 0 0 rgba(79, 70, 229, 0); }
    }
    @keyframes upa-pulse-dot {
        0%, 100% { opacity: 1; transform: scale(1); }
        50%      { opacity: 0.55; transform: scale(0.82); }
    }
    @keyframes upa-bar-grow {
        from { transform: scaleX(0); }
        to   { transform: scaleX(1); }
    }
    @keyframes upa-count-in {
        from { opacity: 0; transform: translateY(8px); }
        to   { opacity: 1; transform: translateY(0); }
    }
"""

# Premium design tokens: light theme, indigo accents, soft shadows, 8px spacing.
_THEME_CSS = """
    :root {
        --upa-bg: #F8FAFF;
        --upa-surface: #FFFFFF;
        --upa-surface-2: #F4F6FC;
        --upa-border: #E4E8F4;
        --upa-border-strong: #D3DAEE;
        --upa-text: #1E293B;
        --upa-text-2: #475569;
        --upa-text-3: #8A93A8;
        --upa-indigo: #4F46E5;
        --upa-indigo-soft: #EEF0FE;
        --upa-indigo-border: #D8DCFB;
        --upa-indigo-deep: #3730A3;
        --upa-shadow-sm: 0 1px 3px rgba(30, 41, 89, 0.07), 0 1px 2px rgba(30, 41, 89, 0.05);
        --upa-shadow-md: 0 6px 20px rgba(30, 41, 89, 0.09), 0 2px 6px rgba(30, 41, 89, 0.05);
        --upa-shadow-lg: 0 18px 44px rgba(50, 60, 120, 0.13), 0 6px 14px rgba(50, 60, 120, 0.07);
        --upa-radius: 18px;
        --upa-ease: cubic-bezier(0.22, 1, 0.36, 1);
    }
"""

# Global app chrome: fonts, scrollbars, Streamlit widget restyling for light theme.
_BASE_LAYOUT_CSS = """
    @import url('https://fonts.googleapis.com/css2?family=Sora:wght@400;500;600;700;800&display=swap');
    @import url('https://fonts.googleapis.com/css2?family=Inter:ital,opsz,wght@0,14..32,300..700;1,14..32,300..600&display=swap');

    html { scroll-behavior: smooth; }

    #MainMenu, footer, header { visibility: hidden; }
    .block-container {
        max-width: min(100%, 1240px) !important;
        padding: 1.5rem clamp(20px, 3vw, 48px) 4.5rem !important;
        margin: 0 auto !important;
    }

    h1, h2, h3, h4 { font-family: 'Sora', sans-serif !important; color: var(--upa-text) !important; }
    h1 { font-weight: 800 !important; letter-spacing: -1.2px !important; line-height: 1.15 !important; }
    h2 { font-weight: 700 !important; letter-spacing: -0.6px !important; line-height: 1.2 !important; }
    h3 { font-weight: 600 !important; letter-spacing: -0.3px !important; }
    h4, p, span, label, div, li { font-family: 'Inter', sans-serif !important; }
    p, span, label, div { color: var(--upa-text-2); }

    /* Entrance animation applied to Streamlit's element blocks */
    div[data-testid="stVerticalBlock"] > div[class^="st-"],
    div[data-testid="stColumn"] {
        animation: upa-fade-up 0.55s var(--upa-ease) both;
    }
    div[data-testid="stVerticalBlock"] > div[class^="st-"]:nth-child(1) { animation-delay: 0.02s; }
    div[data-testid="stVerticalBlock"] > div[class^="st-"]:nth-child(2) { animation-delay: 0.08s; }
    div[data-testid="stVerticalBlock"] > div[class^="st-"]:nth-child(3) { animation-delay: 0.14s; }
    div[data-testid="stVerticalBlock"] > div[class^="st-"]:nth-child(4) { animation-delay: 0.20s; }
    div[data-testid="stVerticalBlock"] > div[class^="st-"]:nth-child(5) { animation-delay: 0.26s; }
    div[data-testid="stVerticalBlock"] > div[class^="st-"]:nth-child(n+6) { animation-delay: 0.32s; }

    /* Text inputs, selects, textareas */
    .stTextInput input, .stSelectbox > div > div, .stTextArea textarea {
        background: var(--upa-surface) !important;
        border: 1px solid var(--upa-border-strong) !important;
        border-radius: 12px !important;
        color: var(--upa-text) !important;
        font-family: 'Inter', sans-serif !important;
        font-size: 0.95rem !important;
        padding: 12px 16px !important;
        transition: border-color 0.25s var(--upa-ease), box-shadow 0.25s var(--upa-ease) !important;
    }
    .stTextInput input::placeholder, .stTextArea textarea::placeholder { color: var(--upa-text-3) !important; }
    .stTextInput input:focus, .stTextArea textarea:focus, .stSelectbox > div > div:focus {
        border-color: var(--upa-indigo) !important;
        box-shadow: 0 0 0 4px rgba(79, 70, 229, 0.12), 0 8px 18px rgba(79, 70, 229, 0.10) !important;
        background: #FDFDFF !important;
        outline: none !important;
    }
    .stTextInput input, .stTextArea textarea {
        transition: border-color 0.25s var(--upa-ease), box-shadow 0.25s var(--upa-ease), background 0.25s var(--upa-ease) !important;
    }
    .stTextInput:hover input, .stTextArea:hover textarea { border-color: #B7C0E8 !important; }
    .stTextInput:focus-within label, .stTextArea:focus-within label { color: var(--upa-indigo) !important; }
    .stTextInput label, .stTextArea label, .stSelectbox label {
        transition: color 0.25s var(--upa-ease);
        color: var(--upa-text-2) !important;
        font-size: 0.875rem !important;
        font-weight: 600 !important;
        letter-spacing: -0.01em;
    }

    /* Buttons */
    button[kind="primary"], button[kind="primaryFormSubmit"] {
        background: linear-gradient(135deg, #4F46E5 0%, #4338CA 100%) !important;
        color: #FFFFFF !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 12px 22px !important;
        font-family: 'Inter', sans-serif !important;
        font-weight: 600 !important;
        font-size: 0.925rem !important;
        box-shadow: 0 4px 14px rgba(79, 70, 229, 0.28) !important;
        transition: transform 0.2s var(--upa-ease), box-shadow 0.25s var(--upa-ease), filter 0.2s var(--upa-ease) !important;
    }
    button[kind="primary"]:hover, button[kind="primaryFormSubmit"]:hover {
        transform: translateY(-2px);
        filter: brightness(1.07);
        box-shadow: 0 8px 22px rgba(79, 70, 229, 0.36) !important;
    }
    button[kind="primary"]:active, button[kind="primaryFormSubmit"]:active { transform: translateY(0) scale(0.985); }
    button[kind="primary"] *, button[kind="primaryFormSubmit"] * { color: #FFFFFF !important; }

    button[kind="secondary"] {
        background: var(--upa-surface) !important;
        color: var(--upa-text) !important;
        border: 1px solid var(--upa-border-strong) !important;
        border-radius: 12px !important;
        font-family: 'Inter', sans-serif !important;
        font-weight: 600 !important;
        box-shadow: var(--upa-shadow-sm) !important;
        transition: transform 0.2s var(--upa-ease), border-color 0.2s var(--upa-ease), box-shadow 0.2s var(--upa-ease) !important;
    }
    button[kind="secondary"]:hover {
        transform: translateY(-1px);
        border-color: var(--upa-indigo) !important;
        color: var(--upa-indigo) !important;
        box-shadow: var(--upa-shadow-md) !important;
    }
    button[kind="secondary"] * { color: var(--upa-text) !important; }
    button[kind="secondary"]:hover * { color: var(--upa-indigo) !important; }

    button[kind="tertiary"] {
        background: transparent !important;
        color: var(--upa-indigo) !important;
        border: 1px solid transparent !important;
        border-radius: 10px !important;
        font-family: 'Inter', sans-serif !important;
        font-weight: 600 !important;
        transition: background 0.2s var(--upa-ease), transform 0.2s var(--upa-ease) !important;
    }
    button[kind="tertiary"]:hover { background: var(--upa-indigo-soft) !important; transform: translateY(-1px); }

    /* Toggle */
    div[data-testid="stToggle"] [role="switch"][aria-checked="true"] { background-color: var(--upa-indigo) !important; }

    /* Camera input */
    div[data-testid="stCameraInput"] button {
        background: linear-gradient(135deg, #4F46E5 0%, #4338CA 100%) !important;
        color: #FFFFFF !important;
        border: none !important;
        border-radius: 12px !important;
    }
    div[data-testid="stCameraInput"] button * { color: #FFFFFF !important; }

    /* Containers, dividers, dataframe, alerts */
    div[data-testid="stContainer"] {
        background: var(--upa-surface) !important;
        border: 1px solid var(--upa-border) !important;
        border-radius: var(--upa-radius) !important;
        box-shadow: var(--upa-shadow-sm) !important;
    }
    hr { border-color: var(--upa-border) !important; margin: 1.25rem 0 !important; }
    .stDataFrame {
        border-radius: 14px;
        overflow: hidden;
        border: 1px solid var(--upa-border);
        box-shadow: var(--upa-shadow-sm);
    }
    .stAlert {
        border-radius: 14px !important;
        border: 1px solid var(--upa-border) !important;
        animation: upa-fade-up 0.4s var(--upa-ease) both;
        font-family: 'Inter', sans-serif !important;
    }
    .stSpinner { color: var(--upa-indigo) !important; }

    /* Dialogs */
    div[data-testid="stDialog"] div[role="dialog"] {
        background: var(--upa-surface);
        border-radius: 22px !important;
        border: 1px solid var(--upa-border);
        box-shadow: var(--upa-shadow-lg) !important;
        animation: upa-fade-up 0.35s var(--upa-ease) both;
    }
    div[data-testid="stDialog"] div[role="dialog"] * { color: var(--upa-text-2); }
    div[data-testid="stDialog"] div[role="dialog"] h1,
    div[data-testid="stDialog"] div[role="dialog"] h2,
    div[data-testid="stDialog"] div[role="dialog"] h3 {
        color: var(--upa-text) !important;
    }

    /* Skeleton loader class, applied via custom markdown */
    .upa-skeleton {
        border-radius: 12px;
        background: linear-gradient(90deg, #EEF1F9 25%, #F8FAFF 50%, #EEF1F9 75%);
        background-size: 800px 100%;
        animation: upa-shimmer 1.4s linear infinite;
    }

    /* Animated progress bar, applied via custom markdown */
    .upa-progress-track {
        width: 100%;
        height: 8px;
        background: var(--upa-surface-2);
        border-radius: 99px;
        overflow: hidden;
    }
    .upa-progress-fill {
        height: 100%;
        border-radius: 99px;
        background: linear-gradient(90deg, #6366F1, #4F46E5);
        transform-origin: left;
        animation: upa-bar-grow 1.1s var(--upa-ease) both;
    }

    ::-webkit-scrollbar { width: 8px; height: 8px; }
    ::-webkit-scrollbar-track { background: transparent; }
    ::-webkit-scrollbar-thumb { background: var(--upa-border-strong); border-radius: 6px; }
    ::-webkit-scrollbar-thumb:hover { background: var(--upa-indigo-border); }
"""


def _inject_core():
    st.markdown(f"""
        <style>{_ANIMATIONS_CSS}{_THEME_CSS}{_BASE_LAYOUT_CSS}</style>
    """, unsafe_allow_html=True)


def style_base_layout():
    _inject_core()


def _floating_orbs():
    return f"""
        <div aria-hidden="true" style="
            position: fixed; inset: 0; z-index: 0; pointer-events: none;
            overflow: hidden;
        ">
            <div style="
                position: absolute; top: -140px; right: -100px;
                width: 460px; height: 460px; border-radius: 50%;
                background: radial-gradient(circle at 30% 30%, rgba(99, 102, 241, 0.16), rgba(99, 102, 241, 0) 70%);
                animation: upa-float 14s ease-in-out infinite;
            "></div>
            <div style="
                position: absolute; bottom: -160px; left: -120px;
                width: 520px; height: 520px; border-radius: 50%;
                background: radial-gradient(circle at 60% 40%, rgba(56, 130, 246, 0.13), rgba(56, 130, 246, 0) 70%);
                animation: upa-drift 20s ease-in-out infinite;
            "></div>
            <div style="
                position: absolute; top: 38%; left: 12%;
                width: 300px; height: 300px; border-radius: 50%;
                background: radial-gradient(circle at 50% 50%, rgba(129, 140, 248, 0.10), rgba(129, 140, 248, 0) 70%);
                animation: upa-float 17s ease-in-out infinite reverse;
            "></div>
        </div>
    """


def style_background_home():
    _inject_core()
    st.markdown(f"""
        <style>
            .stApp {{
                background: linear-gradient(145deg, #FFFFFF 0%, #F4F6FF 55%, #EEF1FB 100%) !important;
                background-size: 200% 200%;
                animation: upa-gradient-pan 18s ease infinite;
                min-height: 100vh;
            }}
            .stApp div[data-testid="stColumn"] {{
                background: rgba(255, 255, 255, 0.82) !important;
                backdrop-filter: blur(14px);
                -webkit-backdrop-filter: blur(14px);
                border: 1px solid var(--upa-border) !important;
                border-radius: 22px !important;
                box-shadow: var(--upa-shadow-md) !important;
                padding: 1.25rem !important;
                transition: transform 0.3s var(--upa-ease), box-shadow 0.3s var(--upa-ease) !important;
            }}
            .stApp div[data-testid="stColumn"]:hover {{
                transform: translateY(-6px);
                box-shadow: var(--upa-shadow-lg) !important;
            }}
        </style>
        {_floating_orbs()}
    """, unsafe_allow_html=True)


def style_background_dashboard():
    _inject_core()
    st.markdown(f"""
        <style>
            .stApp {{
                background: linear-gradient(160deg, #FBFCFF 0%, #F5F7FD 60%, #F0F3FB 100%) !important;
                min-height: 100vh;
            }}
        </style>
        {_floating_orbs()}
    """, unsafe_allow_html=True)


def style_login_panel(element_keys, max_width="520px"):
    """
    Wraps the given Streamlit element keys (e.g. ['teacher_login_username'])
    in a floating, glassy card with soft elevation and entrance animation.
    """
    selectors = ", ".join(f".st-key-{k}" for k in element_keys)
    st.markdown(f"""
        <style>
            {selectors} {{
                background: rgba(255, 255, 255, 0.88);
                backdrop-filter: blur(16px);
                -webkit-backdrop-filter: blur(16px);
                border: 1px solid var(--upa-border);
                border-radius: 22px;
                padding: 26px 30px 20px;
                margin: 6px auto 14px;
                max-width: {max_width};
                box-shadow: 0 24px 54px rgba(50, 60, 120, 0.12), 0 4px 12px rgba(50, 60, 120, 0.06);
                transition: box-shadow 0.35s var(--upa-ease), transform 0.35s var(--upa-ease), border-color 0.35s var(--upa-ease);
                animation: upa-fade-up 0.6s var(--upa-ease) both;
            }}
            {selectors}:hover {{
                transform: translateY(-3px);
                border-color: var(--upa-indigo-border);
                box-shadow: 0 30px 64px rgba(50, 60, 120, 0.16), 0 6px 16px rgba(50, 60, 120, 0.08);
            }}
            {selectors} input {{
                background: var(--upa-surface-2) !important;
            }}
            {selectors} input:focus {{
                background: #FFFFFF !important;
            }}
        </style>
    """, unsafe_allow_html=True)


def stat_counter(label, value, icon=""):
    """Animated stat pill with count-in entrance. Renders inside st.markdown."""
    st.markdown(f"""
        <div style="
            display: inline-flex; align-items: center; gap: 8px;
            background: var(--upa-indigo-soft);
            border: 1px solid var(--upa-indigo-border);
            padding: 6px 14px;
            border-radius: 12px;
            font-family: 'Inter', sans-serif;
            font-size: 0.875rem;
            color: var(--upa-indigo-deep);
            animation: upa-count-in 0.5s var(--upa-ease) both;
        ">{icon} <b style="font-weight: 700;">{value}</b> {label}</div>
    """, unsafe_allow_html=True)


def skeleton_block(height="80px", width="100%", margin="0 0 12px 0", radius="14px"):
    """Elegant shimmering skeleton placeholder for loading states."""
    st.markdown(f"""
        <div class="upa-skeleton" style="height: {height}; width: {width}; margin: {margin}; border-radius: {radius};"></div>
    """, unsafe_allow_html=True)


def progress_bar(percent, height="8px", margin="8px 0 4px 0"):
    """Smooth animated progress bar, 0-100."""
    pct = max(0, min(100, int(percent)))
    st.markdown(f"""
        <div class="upa-progress-track" style="height: {height};">
            <div class="upa-progress-fill" style="width: {pct}%;"></div>
        </div>
    """, unsafe_allow_html=True)


# Camera frame status colors: border + matching glow for the face-capture ring.
CAMERA_STATUS_RINGS = {
    "idle": ("#6366F1", "99, 102, 241"),
    "success": ("#10B981", "16, 185, 129"),
    "error": ("#EF4444", "239, 68, 68"),
    "warn": ("#F59E0B", "245, 158, 11"),
}

_CAMERA_BADGE_COLORS = {
    "idle": ("var(--upa-indigo-soft)", "var(--upa-indigo-border)", "var(--upa-indigo-deep)", "#4F46E5"),
    "success": ("#E7F9F0", "#B5E8CE", "#0E8A5F", "#10B981"),
    "error": ("#FDECEC", "#F5C6C6", "#B93333", "#EF4444"),
    "warn": ("#FDF4E3", "#F0DCB4", "#9C6B0C", "#F59E0B"),
}


def camera_status_badge(status, message):
    """Live status pill shown under the camera frame while capturing a face."""
    bg, border, text, dot = _CAMERA_BADGE_COLORS.get(status, _CAMERA_BADGE_COLORS["idle"])
    st.markdown(f"""
        <div style="
            display: flex; align-items: center; justify-content: center; gap: 10px;
            width: fit-content; margin: 0 auto 14px;
            background: {bg};
            border: 1px solid {border};
            padding: 9px 18px;
            border-radius: 99px;
            font-family: 'Inter', sans-serif;
            font-size: 0.875rem;
            font-weight: 600;
            color: {text};
            box-shadow: var(--upa-shadow-sm);
            animation: upa-fade-up 0.35s var(--upa-ease) both;
        ">
            <span aria-hidden="true" style="
                width: 9px; height: 9px; border-radius: 50%;
                background: {dot}; flex-shrink: 0;
                animation: upa-pulse-dot 1.6s ease-in-out infinite;
            "></span>
            {message}
        </div>
    """, unsafe_allow_html=True)
