import streamlit as st
from src.database.db import enroll_student_to_subject
from src.database.config import supabase
import time


@st.dialog("Enroll in Subject")
def enroll_dialog():
    student_data = st.session_state.get("student_data")
    if not isinstance(student_data, dict) or not student_data.get("id"):
        st.error("Your student session has expired. Please log in again before enrolling.")
        return

    st.write('Enter the subject code provided by your teacher to enroll')
    join_code = st.text_input('Subject Code', placeholder='Eg. CS101')

    if st.button('Enroll now', type='primary', width='stretch'):
        if join_code:
            # ✅ FIX 1: subject_id → id
            res = supabase.table('subjects') \
                .select('id, name, subject_code') \
                .eq('subject_code', join_code) \
                .execute()

            if res.data:
                subject = res.data[0]

                # ✅ FIX 2: student_id → id
                student_id = student_data['id']

                # ✅ FIX 3: subject_id → subject['id']
                check = supabase.table('subject_students') \
                    .select('*') \
                    .eq('subject_id', subject['id']) \
                    .eq('student_id', student_id) \
                    .execute()

                if check.data:
                    st.warning('You are already enrolled in this program')
                else:
                    enroll_student_to_subject(student_id, subject['id'])
                    st.success('Successfully enrolled!')
                    time.sleep(1)
                    st.rerun()
            else:
                st.error('Invalid subject code')

        else:
            st.warning('Please enter a subject code')