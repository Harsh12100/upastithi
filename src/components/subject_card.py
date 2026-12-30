import streamlit as st

def subject_card(name, code, section, stats=None, attendance_summary=None, footer_callback=None):
    html = f"""
        <div style="
            background: #ffffff;
            border: 1px solid #e6e5df;
            padding: 24px;
            border-radius: 20px;
            margin-bottom: 16px;
            box-shadow: 0 8px 24px rgba(29,31,43,0.05);
            transition: transform .2s ease, box-shadow .2s ease;
        ">
        <h3 style="margin:0 0 8px 0; color: #1d1f2b; font-size: 1.3rem; font-family: 'Onest', sans-serif; font-weight: 700;">{name}</h3>
        <p style="color: #555a6e; margin: 0 0 12px 0; font-size: 0.875rem; font-family: 'Onest', sans-serif;">
            Code : <span style="background: #e8ebff; color: #2f3da8; padding: 2px 10px; border-radius: 6px; font-weight: 600;">{code}</span>
            &nbsp;|&nbsp; Section : {section}
        </p>
        """

    if stats:
        html += '<div style="display:flex; gap:8px; flex-wrap:wrap;">'
        for icon, label, value in stats:
            html += f'''
                <div style="
                    background: #f4f5ff;
                    border: 1px solid #dfe2ff;
                    padding: 5px 12px;
                    border-radius: 10px;
                    font-size: 0.85rem;
                    color: #3f4fc0;
                    font-family: 'Onest', sans-serif;
                ">{icon} <b>{value}</b> {label}</div>'''
        html += "</div>"

    if attendance_summary is not None:
        html += f'''<div style="display:inline-flex;align-items:center;gap:7px;background:#f4f5ff;border:1px solid #dfe2ff;padding:7px 12px;border-radius:10px;font-size:.9rem;color:#3f4fc0;font-family:'Onest',sans-serif;font-weight:600;">✅ {attendance_summary}</div>'''

    html += "</div>"

    st.markdown(html, unsafe_allow_html=True)

    if footer_callback:
        footer_callback()
