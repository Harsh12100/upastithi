from src.database.config import supabase
import bcrypt
import streamlit as st



def hash_pass(pwd):
    return bcrypt.hashpw(pwd.encode(), bcrypt.gensalt()).decode()

def check_pass(pwd, hashed):
    return bcrypt.checkpw(pwd.encode(), hashed.encode())


def check_teacher_exists(email):
    # Admin email is stored in the existing unique username column for compatibility.
    response = supabase.table("teachers").select("username").eq("username", email).execute()
    return len(response.data) > 0 



def create_teacher(email, password, name):

    data = { "username" : email, "password": hash_pass(password), "name": name}
    response = supabase.table("teachers").insert(data).execute()
    return response.data


def teacher_login(email, password):
    response = supabase.table("teachers").select("id, username, password, name").eq("username", email).execute()
    if response.data:
        teacher = response.data[0]
        if check_pass(password, teacher['password']):
            return teacher
    return None


def get_all_students():
    response = supabase.table('students').select('id, name, face_embedding, voice_embedding').execute()
    return response.data

def create_student(new_name, face_embedding=None, voice_embedding=None):
    data = {'name': new_name, 'face_embedding':face_embedding, "voice_embedding": voice_embedding}
    response = supabase.table('students').insert(data).execute()
    return response.data


def create_subject(subject_code, name, section, teacher_id):
    data = {"subject_code": subject_code, "name": name, "section": section, "teacher_id": teacher_id}
    response = supabase.table("subjects").insert(data).execute()
    get_teacher_subjects.clear()
    return response.data

@st.cache_data(ttl=30, show_spinner=False)
def get_teacher_subjects(teacher_id):
    # Avoid PostgREST embedded relationships here: older databases may not
    # have foreign-key constraints registered for these related tables.
    response = supabase.table('subjects') \
        .select("*") \
        .eq("teacher_id", teacher_id) \
        .execute()
    subjects = response.data
    if not subjects:
        return subjects

    subject_ids = [subject['id'] for subject in subjects]
    enrollment_rows = supabase.table('subject_students') \
        .select('subject_id') \
        .in_('subject_id', subject_ids) \
        .execute().data
    attendance_rows = supabase.table('attendance_logs') \
        .select('subject_id, timestamp') \
        .in_('subject_id', subject_ids) \
        .execute().data

    enrolled_counts = {}
    session_sets = {}
    for row in enrollment_rows:
        enrolled_counts[row['subject_id']] = enrolled_counts.get(row['subject_id'], 0) + 1
    for row in attendance_rows:
        session_sets.setdefault(row['subject_id'], set()).add(row['timestamp'])

    for subject in subjects:
        subject_id = subject['id']
        subject['total_students'] = enrolled_counts.get(subject_id, 0)
        subject['total_classes'] = len(session_sets.get(subject_id, set()))

    return subjects


def enroll_student_to_subject(student_id, subject_id):
    # Fetch student name first
    student_response = supabase.table('students').select('name').eq('id', student_id).execute()
    student_name = student_response.data[0]['name'] if student_response.data else None

    data = {'student_id': student_id, "subject_id": subject_id, "student_name": student_name}
    response = supabase.table('subject_students').insert(data).execute()
    get_teacher_subjects.clear()
    return response.data


def  unenroll_student_to_subject(student_id, subject_id):
    response= supabase.table('subject_students').delete().eq('student_id', student_id).eq('subject_id', subject_id).execute()
    get_teacher_subjects.clear()
    return response.data



def get_student_subjects(student_id):
    enrollments = supabase.table('subject_students') \
        .select('*') \
        .eq('student_id', student_id) \
        .execute()

    results = []
    for enrollment in enrollments.data:
        subject_response = supabase.table('subjects') \
            .select('*') \
            .eq('id', enrollment['subject_id']) \
            .execute()
        if subject_response.data:
            results.append({**enrollment, 'subjects': subject_response.data[0]})
    return results


def get_student_attendance(student_id):
    try:
        response = supabase.table('attendance_logs') \
            .select('*') \
            .eq('student_id', student_id) \
            .execute()
        
        return response.data

    except Exception as e:
        print("🔥 FULL ERROR:", e)
        raise e
    
def create_attendance(logs):
    response = supabase.table('attendance_logs').insert(logs).execute()
    get_attendance_for_teacher.clear()
    get_teacher_subjects.clear()
    return response.data

@st.cache_data(ttl=15, show_spinner=False)
def get_attendance_for_teacher(teacher_id):
    subject_rows = supabase.table('subjects') \
        .select('*') \
        .eq('teacher_id', teacher_id) \
        .execute().data

    if not subject_rows:
        return []

    subjects_by_id = {subject['id']: subject for subject in subject_rows}
    attendance_rows = supabase.table('attendance_logs') \
        .select('*') \
        .in_('subject_id', list(subjects_by_id)) \
        .execute().data
    return [
        {**row, 'subjects': subjects_by_id[row['subject_id']]}
        for row in attendance_rows
        if row.get('subject_id') in subjects_by_id
    ]

