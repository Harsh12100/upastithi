import streamlit as st


def subject_card(name, code, section, stats=None, footer_callback=None):
    html = f"""
        <div style="
            background: linear-gradient(165deg, #FFFFFF 0%, #F7F8FE 100%);
            border: 1px solid var(--upa-border);
            padding: 22px;
            border-radius: 18px;
            margin-bottom: 14px;
            box-shadow: var(--upa-shadow-sm);
            transition: transform 0.3s var(--upa-ease), box-shadow 0.3s var(--upa-ease), border-color 0.3s var(--upa-ease);
        "
        onmouseover="this.style.transform='translateY(-4px)'; this.style.boxShadow='var(--upa-shadow-lg)'; this.style.borderColor='var(--upa-indigo-border)';"
        onmouseout="this.style.transform='translateY(0)'; this.style.boxShadow='var(--upa-shadow-sm)'; this.style.borderColor='var(--upa-border)';"
        >
            <div style="display:flex; align-items:center; justify-content:space-between; margin-bottom: 4px;">
                <h3 style="
                    margin:0;
                    color: var(--upa-indigo-deep);
                    font-size: 1.2rem;
                    font-family: 'Sora', sans-serif;
                    font-weight: 700;
                    letter-spacing: -0.4px;
                ">{name}</h3>
                <span style="
                    background: var(--upa-indigo-soft);
                    color: var(--upa-indigo);
                    padding: 3px 12px;
                    border-radius: 8px;
                    font-size: 0.8rem;
                    font-weight: 700;
                    font-family: 'Inter', sans-serif;
                    border: 1px solid var(--upa-indigo-border);
                ">{code}</span>
            </div>
            <p style="
                color: var(--upa-text-3);
                margin: 0 0 14px 0;
                font-size: 0.85rem;
                font-family: 'Inter', sans-serif;
            ">Section {section}</p>
        """

    if stats:
        html += '<div style="display:flex; gap:8px; flex-wrap:wrap;">'
        for icon, label, value in stats:
            html += f'''
                <div style="
                    background: var(--upa-surface-2);
                    border: 1px solid var(--upa-border);
                    padding: 5px 12px;
                    border-radius: 10px;
                    font-size: 0.85rem;
                    color: var(--upa-text-2);
                    font-family: 'Inter', sans-serif;
                    animation: upa-count-in 0.5s var(--upa-ease) both;
                ">{icon} <b style="color: var(--upa-text); font-weight: 700;">{value}</b> {label}</div>'''
        html += "</div>"

    html += "</div>"

    st.markdown(html, unsafe_allow_html=True)

    if footer_callback:
        footer_callback()
