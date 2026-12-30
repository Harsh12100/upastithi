import streamlit as st
from src.database.db import enroll_student_to_subject
from src.database.config import supabase
import time


@st.dialog("Quick Enrollment")
def auto_enroll_dialog(subject_code):
    student_data = st.session_state.get("student_data")
    if not isinstance(student_data, dict) or not student_data.get("id"):
        st.info("Log in as a student to enroll in this subject.")
        if st.button('Close', key='close_auto_enroll_no_student'):
            st.query_params.clear()
            st.rerun()
        return
    student_id = student_data['id']

    res = supabase.table('subjects').select('id, name').eq('subject_code', subject_code).execute()  # FIX: 'subject_id' → 'id'
    if not res.data:
        st.error('Subject Code not found!')
        if st.button('Close', key='close_auto_enroll'):
            st.query_params.clear()
            st.rerun()
        return
    subject = res.data[0]

    check = supabase.table('subject_students').select('*').eq('subject_id', subject['id']).eq('student_id', student_id).execute()  # FIX: subject['id']
    if check.data:
        st.info("You're already enrolled!")
        if st.button('Got it!', key='got_it_auto_enroll'):
            st.query_params.clear()
            st.rerun()
        return

    st.markdown(f"Would you like to enroll in **{subject['name']}**?")

    col1, col2 = st.columns(2)
    with col1:
        if st.button('No thanks', key='no_auto_enroll'):
            st.query_params.clear()
            st.rerun()
    with col2:
        if st.button('Yes, enroll now!', type='primary', width='stretch', key='yes_auto_enroll'):
            enroll_student_to_subject(student_id, subject['id'])  # FIX: subject['id']
            st.success('Joined successfully!')
            st.query_params.clear()
            time.sleep(2)
            st.rerun()
