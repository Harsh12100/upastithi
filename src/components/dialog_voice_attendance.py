
import streamlit as st
import traceback

from src.pipelines.voice_pipeline import process_bulk_audio
from src.database.config import supabase
import pandas as pd
from src.components.dialog_attendance_results import show_attendance_result
from datetime import datetime
import json
import numpy as np


@st.dialog('Voice Attendance')
def voice_attendance_dialog(selected_subject_id):
    st.write(
        'Record audio of students saying I am present. '
        'Then AI will recognize the students'
    )

    audio_data = st.audio_input("Record classroom audio")

    if st.button(
        'Analyze Audio',
        width='stretch',
        type='primary',
        key='analyze_voice_audio'
    ):
        if not audio_data:
            st.warning('Record classroom audio first.')
            return

        with st.spinner('Processing Audio data...'):

            enrolled_res = supabase.table('subject_students').select(
                'student_id, student_name'
            ).eq('subject_id', selected_subject_id).execute()

            enrollments = enrolled_res.data

            if not enrollments:
                st.warning('No students enrolled in this subject')
                return

            student_ids = [row['student_id'] for row in enrollments]

            student_res = supabase.table('students').select(
                'id, name, voice_embedding'
            ).in_('id', student_ids).execute()

            students_by_id = {
                row['id']: row for row in student_res.data
            }

            enrolled_students = []
            candidates_dict = {}

            for enrollment in enrollments:
                student = students_by_id.get(enrollment['student_id'])

                if not student:
                    continue

                enrolled_students.append({
                    'id': student['id'],
                    'name': (
                        student.get('name')
                        or enrollment.get('student_name')
                        or 'Student'
                    ),
                })

                emb = student.get('voice_embedding')

                if emb:
                    if isinstance(emb, str):
                        emb = json.loads(emb)

                    candidates_dict[student['id']] = np.asarray(
                        emb,
                        dtype=np.float32
                    )

            if not candidates_dict:
                st.error(
                    'No enrolled students have voice profiles registered'
                )
                return

            # Detailed voice analysis error reporting
            try:
                audio_bytes = audio_data.read()

                detected_scores = process_bulk_audio(
                    audio_bytes,
                    candidates_dict
                )

            except Exception as exc:
                st.error(f'Voice analysis failed: {exc}')
                st.exception(exc)
                st.code(traceback.format_exc())
                return

            results, attendance_to_log = [], []

            current_timestamp = datetime.now().strftime(
                "%Y-%m-%dT%H:%M:%S"
            )

            for node in enrolled_students:
                student = node

                score = detected_scores.get(student['id'], 0.0)
                is_present = bool(score > 0)

                results.append({
                    "Name": student['name'],
                    "ID": student['id'],
                    "Score": score if is_present else "-",
                    "Status": (
                        "✅ Present" if is_present else "❌ Absent"
                    )
                })

                attendance_to_log.append({
                    'student_id': student['id'],
                    'student_name': student['name'],
                    'subject_id': selected_subject_id,
                    'timestamp': current_timestamp,
                    'is_present': bool(is_present)
                })

            st.session_state.voice_attendance_results = (
                pd.DataFrame(results),
                attendance_to_log
            )

    if st.session_state.get('voice_attendance_results'):
        st.divider()

        df_results, logs = st.session_state.voice_attendance_results

        show_attendance_result(df_results, logs)
