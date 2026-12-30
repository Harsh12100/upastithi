import streamlit as st


from supabase import create_client, Client, ClientOptions

# Streamlit runs database calls on the server, so prefer the private Supabase
# service-role key when configured. Keep it in secrets.toml, never in client UI.
supabase_key = st.secrets.get("SUPABASE_SERVICE_ROLE_KEY") or st.secrets["SUPABASE_KEY"]

supabase: Client = create_client(
    st.secrets["SUPABASE_URL"],
    supabase_key,
    options=ClientOptions(postgrest_client_timeout=30)
)
