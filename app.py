
import streamlit as st
import mysql.connector
import hashlib


# =====================================
# PAGE CONFIGURATION
# =====================================

st.set_page_config(
    page_title="Student Management System",
    page_icon="🎓",
    layout="wide"
)

# =====================================
# CUSTOM DARK EARTHY THEME
# =====================================

st.markdown("""
<style>

/* MAIN BACKGROUND */
.stApp {
    background-color: #17191C;
    color: #E8E9EB;
}

/* SIDEBAR */
[data-testid="stSidebar"] {
    background-color: #202329;
}

/* MAIN CONTENT */
.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
}

/* HEADINGS */
h1, h2, h3 {
    color: #B1C7D4 !important;
}

/* NORMAL TEXT */
p, label, .stMarkdown {
    color: #E0E2E4;
}

/* METRIC CARDS */
[data-testid="stMetric"] {
    background-color: #24282E;
    border: 1px solid #605246;
    padding: 18px;
    border-radius: 12px;
}

/* CONTAINERS */
[data-testid="stVerticalBlockBorderWrapper"] {
    border: 1px solid #605246;
    border-radius: 12px;
}

/* INPUTS */
.stTextInput input,
.stNumberInput input,
.stSelectbox div[data-baseweb="select"] {
    background-color: #292D33;
    color: #E8E9EB;
    border-radius: 8px;
}

/* BUTTONS */
.stButton button,
.stFormSubmitButton button {
    background-color: #596B7A;
    color: #F0F3F5 !important;
    border: 1px solid #718392;
    border-radius: 8px;
    font-weight: 600;
}

/* BUTTON HOVER */
.stButton button:hover,
.stFormSubmitButton button:hover {
    background-color: #718392;
    color: #FFFFFF !important;
    border: 1px solid #AAB9C4;
}

/* SUCCESS MESSAGE */
div[data-testid="stAlert"][kind="success"] {
    background-color: #34443B;
    border: 1px solid #657D6D;
    color: #D5E2D8;
    border-radius: 10px;
}

/* CHECKBOX */
.stCheckbox label {
    color: #E0E2E4 !important;
}

/* ALERT TEXT */
[data-testid="stAlert"] {
    color: #E8E9EB !important;
    border-radius: 10px;
}

/* DATAFRAME */
[data-testid="stDataFrame"] {
    border: 1px solid #605246;
    border-radius: 10px;
}

/* DIVIDER */
hr {
    border-color: #605246;
}

/* CAPTION */
.stCaption {
    color: #A9A497 !important;
}

/* WARNING / DELETE CONFIRMATION */
div[data-testid="stAlert"][kind="warning"] {
    background-color: #45413B;
    border: 1px solid #A1947F;
    color: #E4D9C8;
    border-radius: 10px;
}


</style>
""", unsafe_allow_html=True)


# =====================================
# DATABASE CONNECTION
# =====================================


def get_connection():
    return mysql.connector.connect(
        host=st.secrets["tidb"]["host"],
        user=st.secrets["tidb"]["user"],
        password=st.secrets["tidb"]["password"],
        database=st.secrets["tidb"]["database"],
        port=st.secrets["tidb"]["port"],
        ssl_ca="isrgrootx1.pem",
        ssl_verify_cert=True,
        ssl_verify_identity=True
    )



# =====================================
# PASSWORD HASHING
# =====================================

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()


# =====================================
# LOGIN FUNCTION
# =====================================

def login(username, password):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    password_hash = hash_password(password)

    cursor.execute("""
        SELECT user_id, username, password, role, id_student
        FROM users
        WHERE username = %s AND password = %s
    """, (username, password_hash))

    user = cursor.fetchone()

    cursor.close()
    conn.close()

    return user


# =====================================
# SESSION STATE
# =====================================

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "user" not in st.session_state:
    st.session_state.user = None

if "success_message" not in st.session_state:
    st.session_state.success_message = None

if "update_success_message" not in st.session_state:
    st.session_state.update_success_message = None


# =====================================
# LOGIN PAGE
# =====================================

if not st.session_state.logged_in:

    st.markdown(
        """
        <div style="text-align: center; padding: 25px 0 10px 0;">
            <h1>🎓 Student Management System</h1>
            <p style="font-size: 16px; color: #A0A0A0;">
                Online Student Enrollment and Academic
                Performance Management System
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.divider()

    # CENTER LOGIN FORM
    left, center, right = st.columns([1, 1.5, 1])

    with center:

        st.subheader("Welcome Back")
        st.caption("Please login to access your account.")

        with st.form("login_form"):

            username = st.text_input("Username")

            password = st.text_input(
                "Password",
                type="password"
            )

            login_button = st.form_submit_button(
                "Login",
                use_container_width=True
            )

        if login_button:

            try:
                user = login(username, password)

                if user:
                    st.session_state.logged_in = True
                    st.session_state.user = user
                    st.rerun()

                else:
                    st.error("Invalid username or password.")

            except mysql.connector.Error as err:
                st.error(f"Database error: {err}")

    st.divider()

    st.markdown(
        """
        <div style="text-align: center; color: #888888;
                    font-size: 12px; padding: 10px;">
            Student Management System | Academic Management
        </div>
        """,
        unsafe_allow_html=True
    )


# =====================================
# DASHBOARD
# =====================================

else:

    user = st.session_state.user

    st.sidebar.title("🎓 Student Management System")
    st.sidebar.write(f"Welcome, **{user['username']}**")
    st.sidebar.write(f"Role: **{user['role']}**")

    if st.sidebar.button("Logout"):
        st.session_state.logged_in = False
        st.session_state.user = None
        st.rerun()


    # =================================
    # ADMIN DASHBOARD
    # =================================

    if user["role"] == "Admin":

        # DASHBOARD HEADER
        st.markdown(
            """
            <div style="
                background: linear-gradient(120deg, #172B4D, #315B8A);
                padding: 28px;
                border-radius: 14px;
                color: white;
                margin-bottom: 25px;
            ">
                <h1 style="color: white; margin-bottom: 5px;">
                    Admin Dashboard
                </h1>
                <p style="color: #DCE6F2; margin-bottom: 0;">
                    Welcome to the Student Management System.
                    Manage students, courses, enrollments, and academic results.
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )

        tables = [
            "student",
            "lecturer",
            "course_presentation",
            "enrollment",
            "assessment_result"
        ]

        try:
            conn = get_connection()
            cursor = conn.cursor()

            # DATABASE OVERVIEW
            st.subheader("📊 Database Overview")
            st.caption("Overview of records stored in the database.")

            cols = st.columns(5)

            for i, table in enumerate(tables):

                cursor.execute(
                    f"SELECT COUNT(*) FROM `{table}`"
                )

                total = cursor.fetchone()[0]

                with cols[i]:
                    with st.container(border=True):
                        st.metric(
                            label=table.replace("_", " ").title(),
                            value=total
                        )

            st.divider()

            # DATABASE MANAGEMENT
            st.subheader("🗄️ Database Management")
            st.caption("Select a table to view its records.")

            with st.container(border=True):

                selected_table = st.selectbox(
                    "Select Database Table",
                    tables,
                    format_func=lambda x: x.replace("_", " ").title()
                )

                cursor.execute(
                    f"SELECT * FROM `{selected_table}`"
                )

                rows = cursor.fetchall()
                columns = [
                    desc[0]
                    for desc in cursor.description
                ]

                data = [
                    dict(zip(columns, row))
                    for row in rows
                ]

                st.markdown(
                    f"**{selected_table.replace('_', ' ').title()} Records**"
                )

                st.caption(f"Total records: {len(data)}")

                display_data = [
                    {
                        key: ("—" if value is None else value)
                        for key, value in row.items()
                    }
                    for row in data
                ]

                st.dataframe(
                    display_data,
                    use_container_width=True,
                    hide_index=True,
                    height=400
                )

            cursor.close()
            conn.close()

        except mysql.connector.Error as err:
            st.error(f"Database error: {err}")

        # =================================
        # INSERT STUDENT
        # =================================

        if selected_table == "student":

            st.markdown("""
            <div style="
                background-color: #354D60;
                padding: 14px 18px;
                border-radius: 10px;
                margin: 15px 0;
                border-left: 5px solid #849AAD;
            ">
                <h3 style="color: #E1EAF0; margin: 0;">
                    ➕ Insert New Student
                </h3>
                <p style="color: #C5D3DE; margin: 5px 0 0 0;">
                    Add a new student record to the database.
                </p>
            </div>
            """, unsafe_allow_html=True)

            
            with st.form("insert_student_form"):

                col1, col2 = st.columns(2)

                with col1:
                    student_id = st.number_input(
                        "Student ID",
                        min_value=1,
                        step=1
                    )

                    highest_education = st.selectbox(
                        "Highest Education",
                        [
                            "HE Qualification",
                            "A Level or Equivalent",
                            "Lower Than A Level",
                            "Post Graduate Qualification",
                            "No Formal quals"
                        ]
                    )

                with col2:
                    gender = st.selectbox(
                        "Gender",
                        ["M", "F"]
                    )

                    age_band = st.selectbox(
                        "Age Band",
                        ["0-35", "35-55", "55<="]
                    )

                submit_student = st.form_submit_button(
                "Insert Student",
                use_container_width=True,
                type="secondary"
            )

            if submit_student:
                # Clear previous success message
                st.session_state.success_message = None

                try:
                    conn = get_connection()
                    cursor = conn.cursor()

                    cursor.execute("""
                        INSERT INTO student
                        (id_student, gender, highest_education, age_band)
                        VALUES (%s, %s, %s, %s)
                    """, (
                        int(student_id),
                        gender,
                        highest_education,
                        age_band
                    ))

                    conn.commit()

                    cursor.close()
                    conn.close()

                    st.session_state.success_message = "Student successfully inserted!"
                    st.rerun()

                except mysql.connector.IntegrityError:
                    st.error(
                        "Student ID already exists. "
                        "Please use another ID."
                    )

                except mysql.connector.Error as err:
                    st.error(f"Database error: {err}")

            if st.session_state.success_message:
                st.success(st.session_state.success_message)

                if st.button("Close message"):
                    st.session_state.success_message = None
                    st.rerun()

            
            # =================================
            # UPDATE STUDENT
            # =================================

            st.markdown("""
            <div style="
                background-color: #51483D;
                padding: 14px 18px;
                border-radius: 10px;
                margin: 15px 0;
                border-left: 5px solid #A1947F;
            ">
                <h3 style="color: #EEE3D3; margin: 0;">
                    ✏️ Update Student
                </h3>
                <p style="color: #D0C3B2; margin: 5px 0 0 0;">
                    Modify the information of an existing student.
                </p>
            </div>
            """, unsafe_allow_html=True)
            try:
                conn = get_connection()
                cursor = conn.cursor(dictionary=True)

                cursor.execute("""
                    SELECT id_student
                    FROM student
                    ORDER BY id_student
                """)

                student_ids = [
                    row["id_student"]
                    for row in cursor.fetchall()
                ]

                cursor.close()
                conn.close()

                if student_ids:
                    selected_student = st.selectbox(
                        "Select Student ID to Update",
                        student_ids
                    )

                    conn = get_connection()
                    cursor = conn.cursor(dictionary=True)

                    cursor.execute("""
                        SELECT *
                        FROM student
                        WHERE id_student = %s
                    """, (selected_student,))

                    student_data = cursor.fetchone()

                    cursor.close()
                    conn.close()

                    
                    with st.form("update_student_form"):

                        col1, col2 = st.columns(2)

                        with col1:
                            new_gender = st.selectbox(
                                "Gender",
                                ["M", "F"],
                                index=["M", "F"].index(
                                    student_data["gender"]
                                )
                            )

                            education_options = [
                                "HE Qualification",
                                "A Level or Equivalent",
                                "Lower Than A Level",
                                "Post Graduate Qualification",
                                "No Formal quals"
                            ]

                            new_education = st.selectbox(
                                "Highest Education",
                                education_options,
                                index=education_options.index(
                                    student_data["highest_education"]
                                )
                            )

                        with col2:
                            age_options = ["0-35", "35-55", "55<="]

                            new_age = st.selectbox(
                                "Age Band",
                                age_options,
                                index=age_options.index(
                                    student_data["age_band"]
                                )
                            )

                            st.write("**Selected Student ID**")
                            st.write(selected_student)

                        update_button = st.form_submit_button(
                        "Update Student",
                        use_container_width=True,
                        type="secondary"
                    )


                    if update_button:
                        conn = get_connection()
                        cursor = conn.cursor()

                        cursor.execute("""
                            UPDATE student
                            SET gender = %s,
                                highest_education = %s,
                                age_band = %s
                            WHERE id_student = %s
                        """, (
                            new_gender,
                            new_education,
                            new_age,
                            selected_student
                        ))

                        conn.commit()
                        cursor.close()
                        conn.close()

                        st.session_state.update_success_message = "Student successfully updated!"
                        st.rerun()

                else:
                    st.info("No student records available.")

            except mysql.connector.Error as err:
                st.error(f"Database error: {err}")

            if st.session_state.update_success_message:
                st.success(st.session_state.update_success_message)

                if st.button("Close update message"):
                    st.session_state.update_success_message = None
                    st.rerun()

            # =================================
            # DELETE STUDENT
            # =================================

            st.markdown("""
            <div style="
                background-color: #503438;
                padding: 14px 18px;
                border-radius: 10px;
                margin: 15px 0;
                border-left: 5px solid #A65D60;
            ">
                <h3 style="color: #F0D6D5; margin: 0;">
                    🗑️ Delete Student
                </h3>
                <p style="color: #D9BFC1; margin: 5px 0 0 0;">
                    Remove a student record from the database.
                </p>
            </div>
            """, unsafe_allow_html=True)

            try:
                conn = get_connection()
                cursor = conn.cursor()

                cursor.execute("""
                    SELECT id_student
                    FROM student
                    ORDER BY id_student
                """)

                student_ids = [row[0] for row in cursor.fetchall()]

                cursor.close()
                conn.close()

                if student_ids:
                    selected_delete_student = st.selectbox(
                        "Select Student ID to Delete",
                        student_ids,
                        key="delete_student_select"
                    )

                    with st.container(border=True):

                        st.markdown(
                        """
                        <div style="
                            background-color: #45413B;
                            border: 1px solid #A1947F;
                            padding: 14px 16px;
                            border-radius: 8px;
                            margin-bottom: 12px;
                        ">
                            <p style="
                                color: #E4D9C8;
                                margin: 0;
                            ">
                                ⚠️ Please confirm before deleting this student record.
                            </p>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

                        confirm_delete = st.checkbox(
                            "I confirm that I want to delete this student.",
                            key="confirm_delete_student"
                        )

                    if st.button(
                        "🗑️ Delete Student",
                        key="delete_student_button",
                        use_container_width=True,
                        type="secondary"
                    ):

                        if confirm_delete:
                            conn = get_connection()
                            cursor = conn.cursor()

                            cursor.execute("""
                                SELECT COUNT(*)
                                FROM enrollment
                                WHERE id_student = %s
                            """, (selected_delete_student,))

                            enrollment_count = cursor.fetchone()[0]

                            cursor.execute("""
                                SELECT COUNT(*)
                                FROM users
                                WHERE id_student = %s
                            """, (selected_delete_student,))

                            user_count = cursor.fetchone()[0]

                            if enrollment_count > 0 or user_count > 0:
                                st.markdown(
                                    """
                                    <div style="
                                        background-color: #45413B;
                                        border: 1px solid #A1947F;
                                        padding: 14px 16px;
                                        border-radius: 8px;
                                        margin-bottom: 12px;
                                    ">
                                        <p style="
                                            color: #E4D9C8;
                                            margin: 0;
                                        ">
                                            ⚠️ Cannot delete this student because
                                            related enrollment or user records exist.
                                        </p>
                                    </div>
                                    """,
                                    unsafe_allow_html=True
                                )
                            else:
                                cursor.execute("""
                                    DELETE FROM student
                                    WHERE id_student = %s
                                """, (selected_delete_student,))

                                conn.commit()

                                cursor.close()
                                conn.close()

                                st.session_state.student_delete_success = True
                                st.rerun()

                            cursor.close()
                            conn.close()

                        else:
                            st.warning("Please confirm before deleting.")

                else:
                    st.info("No student records available.")

            except mysql.connector.Error as err:
                st.error(f"Database error: {err}")

            if st.session_state.get("student_delete_success", False):
                st.success("Student successfully deleted!")

                if st.button("Close message", key="close_student_delete_message"):
                    st.session_state.student_delete_success = False
                    st.rerun()


        #INSERT LECTURER
        #===========================
        elif selected_table == "lecturer":

            st.divider()
            st.subheader("➕ Insert New Lecturer")

            with st.form("insert_lecturer_form"):

                lecturer_id = st.text_input("Lecturer ID")
                lecturer_name = st.text_input("Lecturer Name")
                lecturer_email = st.text_input("Lecturer Email")
                department = st.text_input("Department")

                submit_lecturer = st.form_submit_button("Insert Lecturer")

            if submit_lecturer:

                st.session_state.lecturer_insert_success = False

                try:
                    conn = get_connection()
                    cursor = conn.cursor()

                    cursor.execute("""
                        INSERT INTO lecturer
                        (lecturer_id, lecturer_name, lecturer_email, department)
                        VALUES (%s, %s, %s, %s)
                    """, (
                        lecturer_id,
                        lecturer_name,
                        lecturer_email,
                        department
                    ))

                    conn.commit()
                    cursor.close()
                    conn.close()

                    st.session_state.lecturer_insert_success = True
                    st.rerun()

                except mysql.connector.IntegrityError:
                    st.error("Lecturer ID already exists.")

                except mysql.connector.Error as err:
                    st.error(f"Database error: {err}")

            if st.session_state.get("lecturer_insert_success", False):
                st.success("Lecturer successfully inserted!")

                if st.button("Close message", key="close_lecturer_message"):
                    st.session_state.lecturer_insert_success = False
                    st.rerun()

            # =================================
            # UPDATE LECTURER
            # =================================

            st.divider()
            st.subheader("✏️ Update Lecturer")

            try:
                conn = get_connection()
                cursor = conn.cursor()

                cursor.execute("""
                    SELECT lecturer_id, lecturer_name
                    FROM lecturer
                    ORDER BY lecturer_id
                """)

                lecturers = cursor.fetchall()

                cursor.close()
                conn.close()

                if lecturers:
                    lecturer_options = {
                        f"{row[0]} - {row[1]}": row[0]
                        for row in lecturers
                    }

                    selected_lecturer = st.selectbox(
                        "Select Lecturer to Update",
                        options=list(lecturer_options.keys()),
                        key="update_lecturer_select"
                    )

                    selected_lecturer_id = lecturer_options[selected_lecturer]

                    conn = get_connection()
                    cursor = conn.cursor()

                    cursor.execute("""
                        SELECT lecturer_name, lecturer_email, department
                        FROM lecturer
                        WHERE lecturer_id = %s
                    """, (selected_lecturer_id,))

                    lecturer_data = cursor.fetchone()

                    cursor.close()
                    conn.close()

                    if lecturer_data:
                        with st.form("update_lecturer_form"):

                            new_name = st.text_input(
                                "Lecturer Name",
                                value=lecturer_data[0]
                            )

                            new_email = st.text_input(
                                "Lecturer Email",
                                value=lecturer_data[1]
                            )

                            new_department = st.text_input(
                                "Department",
                                value=lecturer_data[2]
                            )

                            submit_update = st.form_submit_button(
                                "Update Lecturer"
                            )

                        if submit_update:
                            try:
                                conn = get_connection()
                                cursor = conn.cursor()

                                cursor.execute("""
                                    UPDATE lecturer
                                    SET lecturer_name = %s,
                                        lecturer_email = %s,
                                        department = %s
                                    WHERE lecturer_id = %s
                                """, (
                                    new_name,
                                    new_email,
                                    new_department,
                                    selected_lecturer_id
                                ))

                                conn.commit()
                                cursor.close()
                                conn.close()

                                st.session_state.lecturer_update_success = True
                                st.rerun()

                            except mysql.connector.Error as err:
                                st.error(f"Database error: {err}")

                else:
                    st.info("No lecturer records available.")

            except mysql.connector.Error as err:
                st.error(f"Database error: {err}")

            if st.session_state.get("lecturer_update_success", False):
                st.success("Lecturer successfully updated!")

                if st.button(
                    "Close message",
                    key="close_lecturer_update_message"
                ):
                    st.session_state.lecturer_update_success = False
                    st.rerun()

            # =================================
            # DELETE LECTURER
            # =================================

            st.divider()
            st.subheader("🗑️ Delete Lecturer")

            try:
                conn = get_connection()
                cursor = conn.cursor()

                cursor.execute("""
                    SELECT lecturer_id, lecturer_name
                    FROM lecturer
                    ORDER BY lecturer_id
                """)

                lecturers = cursor.fetchall()

                cursor.close()
                conn.close()

                if lecturers:
                    lecturer_options = {
                        f"{row[0]} - {row[1]}": row[0]
                        for row in lecturers
                    }

                    selected_lecturer_delete = st.selectbox(
                        "Select Lecturer to Delete",
                        options=list(lecturer_options.keys()),
                        key="delete_lecturer_select"
                    )

                    lecturer_id_delete = lecturer_options[
                        selected_lecturer_delete
                    ]

                    confirm_delete = st.checkbox(
                        "I confirm that I want to delete this lecturer.",
                        key="confirm_delete_lecturer"
                    )

                    if st.button(
                        "Delete Lecturer",
                        key="delete_lecturer_button"
                    ):

                        if confirm_delete:
                            conn = get_connection()
                            cursor = conn.cursor()

                            cursor.execute("""
                                SELECT COUNT(*)
                                FROM enrollment
                                WHERE lecturer_id = %s
                            """, (lecturer_id_delete,))

                            related_records = cursor.fetchone()[0]

                            if related_records > 0:
                                st.warning(
                                    "Cannot delete this lecturer because "
                                    "enrollment records are still linked to them."
                                )

                            else:
                                cursor.execute("""
                                    DELETE FROM lecturer
                                    WHERE lecturer_id = %s
                                """, (lecturer_id_delete,))

                                conn.commit()

                                st.session_state.lecturer_delete_success = True
                                st.rerun()

                            cursor.close()
                            conn.close()

                        else:
                            st.warning("Please confirm before deleting.")

                else:
                    st.info("No lecturer records available.")

            except mysql.connector.Error as err:
                st.error(f"Database error: {err}")

            if st.session_state.get("lecturer_delete_success", False):
                st.success("Lecturer successfully deleted!")

                if st.button(
                    "Close message",
                    key="close_lecturer_delete_message"
                ):
                    st.session_state.lecturer_delete_success = False
                    st.rerun()

        elif selected_table == "course_presentation":

            # =================================
            # INSERT COURSE PRESENTATION
            # =================================

            st.divider()
            st.subheader("➕ Insert Course Presentation")

            with st.form("insert_course_presentation_form"):

                code_module = st.text_input("Module Code")
                code_presentation = st.text_input("Presentation Code")
                n_assessments = st.number_input(
                    "Number of Assessments Available",
                    min_value=0,
                    step=1
                )

                submit_insert = st.form_submit_button(
                    "Insert Course Presentation"
                )

            if submit_insert:
                try:
                    conn = get_connection()
                    cursor = conn.cursor()

                    cursor.execute("""
                        INSERT INTO course_presentation
                        (code_module, code_presentation, n_assessments_available)
                        VALUES (%s, %s, %s)
                    """, (
                        code_module,
                        code_presentation,
                        n_assessments
                    ))

                    conn.commit()
                    cursor.close()
                    conn.close()

                    st.session_state.course_presentation_insert_success = True
                    st.rerun()

                except mysql.connector.Error as err:
                    st.error(f"Database error: {err}")

            if st.session_state.get(
                "course_presentation_insert_success", False
            ):
                st.success("Course Presentation successfully inserted!")

                if st.button(
                    "Close message",
                    key="close_course_presentation_insert_message"
                ):
                    st.session_state.course_presentation_insert_success = False
                    st.rerun()

            # =================================
            # UPDATE COURSE PRESENTATION
            # =================================

            st.divider()
            st.subheader("✏️ Update Course Presentation")

            try:
                conn = get_connection()
                cursor = conn.cursor()

                cursor.execute("""
                    SELECT code_module, code_presentation
                    FROM course_presentation
                    ORDER BY code_module, code_presentation
                """)

                presentations = cursor.fetchall()

                cursor.close()
                conn.close()

                if presentations:
                    presentation_options = {
                        f"{row[0]} - {row[1]}": (row[0], row[1])
                        for row in presentations
                    }

                    selected_presentation = st.selectbox(
                        "Select Course Presentation to Update",
                        options=list(presentation_options.keys()),
                        key="update_course_presentation_select"
                    )

                    selected_module, selected_code = presentation_options[
                        selected_presentation
                    ]

                    conn = get_connection()
                    cursor = conn.cursor()

                    cursor.execute("""
                        SELECT n_assessments_available
                        FROM course_presentation
                        WHERE code_module = %s
                        AND code_presentation = %s
                    """, (selected_module, selected_code))

                    presentation_data = cursor.fetchone()

                    cursor.close()
                    conn.close()

                    if presentation_data:
                        with st.form("update_course_presentation_form"):

                            new_n_assessments = st.number_input(
                                "Number of Assessments Available",
                                min_value=0,
                                value=int(presentation_data[0]),
                                step=1
                            )

                            submit_update = st.form_submit_button(
                                "Update Course Presentation"
                            )

                        if submit_update:
                            try:
                                conn = get_connection()
                                cursor = conn.cursor()

                                cursor.execute("""
                                    UPDATE course_presentation
                                    SET n_assessments_available = %s
                                    WHERE code_module = %s
                                    AND code_presentation = %s
                                """, (
                                    new_n_assessments,
                                    selected_module,
                                    selected_code
                                ))

                                conn.commit()
                                cursor.close()
                                conn.close()

                                st.session_state.course_presentation_update_success = True
                                st.rerun()

                            except mysql.connector.Error as err:
                                st.error(f"Database error: {err}")

                else:
                    st.info("No course presentation records available.")

            except mysql.connector.Error as err:
                st.error(f"Database error: {err}")

            if st.session_state.get(
                "course_presentation_update_success", False
            ):
                st.success("Course Presentation successfully updated!")

                if st.button(
                    "Close message",
                    key="close_course_presentation_update_message"
                ):
                    st.session_state.course_presentation_update_success = False
                    st.rerun()  

            # =================================
            # DELETE COURSE PRESENTATION
            # =================================

            st.divider()
            st.subheader("🗑️ Delete Course Presentation")

            try:
                conn = get_connection()
                cursor = conn.cursor()

                cursor.execute("""
                    SELECT code_module, code_presentation
                    FROM course_presentation
                    ORDER BY code_module, code_presentation
                """)

                presentations = cursor.fetchall()

                cursor.close()
                conn.close()

                if presentations:
                    presentation_options = {
                        f"{row[0]} - {row[1]}": (row[0], row[1])
                        for row in presentations
                    }

                    selected_presentation_delete = st.selectbox(
                        "Select Course Presentation to Delete",
                        options=list(presentation_options.keys()),
                        key="delete_course_presentation_select"
                    )

                    selected_module, selected_code = presentation_options[
                        selected_presentation_delete
                    ]

                    confirm_delete = st.checkbox(
                        "I confirm that I want to delete this course presentation.",
                        key="confirm_delete_course_presentation"
                    )

                    if st.button("Delete Course Presentation"):
                        if confirm_delete:
                            conn = get_connection()
                            cursor = conn.cursor()

                            cursor.execute("""
                                SELECT COUNT(*)
                                FROM enrollment
                                WHERE code_module = %s
                                AND code_presentation = %s
                            """, (selected_module, selected_code))

                            enrollment_count = cursor.fetchone()[0]

                            cursor.execute("""
                                SELECT COUNT(*)
                                FROM assessment_result
                                WHERE code_module = %s
                                AND code_presentation = %s
                            """, (selected_module, selected_code))

                            result_count = cursor.fetchone()[0]

                            if enrollment_count > 0 or result_count > 0:
                                st.warning(
                                    "Cannot delete this course presentation "
                                    "because related enrollment or assessment "
                                    "result records exist."
                                )
                            else:
                                cursor.execute("""
                                    DELETE FROM course_presentation
                                    WHERE code_module = %s
                                    AND code_presentation = %s
                                """, (selected_module, selected_code))

                                conn.commit()

                                st.session_state.course_presentation_delete_success = True
                                st.rerun()

                            cursor.close()
                            conn.close()

                        else:
                            st.warning("Please confirm before deleting.")

                else:
                    st.info("No course presentation records available.")

            except mysql.connector.Error as err:
                st.error(f"Database error: {err}")

            if st.session_state.get(
                "course_presentation_delete_success", False
            ):
                st.success("Course Presentation successfully deleted!")

                if st.button(
                    "Close message",
                    key="close_course_presentation_delete_message"
                ):
                    st.session_state.course_presentation_delete_success = False
                    st.rerun() 

        
        elif selected_table == "enrollment":

            # =================================
            # INSERT ENROLLMENT
            # =================================

            st.divider()
            st.subheader("➕ Insert Enrollment")

            try:
                conn = get_connection()
                cursor = conn.cursor()

                cursor.execute("""
                    SELECT id_student
                    FROM student
                    ORDER BY id_student
                """)
                students = [row[0] for row in cursor.fetchall()]

                cursor.execute("""
                    SELECT code_module, code_presentation
                    FROM course_presentation
                    ORDER BY code_module, code_presentation
                """)
                presentations = cursor.fetchall()

                cursor.execute("""
                    SELECT lecturer_id
                    FROM lecturer
                    ORDER BY lecturer_id
                """)
                lecturers = [row[0] for row in cursor.fetchall()]

                cursor.close()
                conn.close()

                if students and presentations and lecturers:

                    # DATE CHECKBOXES
                    has_date_registration = st.checkbox(
                        "Add Date Registration?",
                        value=False,
                        key="add_date_registration"
                    )

                    has_date_unregistration = st.checkbox(
                        "Add Date Unregistration?",
                        value=False,
                        key="add_date_unregistration"
                    )

                    # DATE INPUTS
                    date_registration_input = None
                    date_unregistration_input = None

                    if has_date_registration:
                        date_registration_input = st.text_input(
                            "Date Registration",
                            placeholder="Example: -50",
                            key="date_registration_input"
                        )

                    if has_date_unregistration:
                        date_unregistration_input = st.text_input(
                            "Date Unregistration",
                            placeholder="Example: 12",
                            key="date_unregistration_input"
                        )

                    # ENROLLMENT FORM
                    with st.form("insert_enrollment_form"):

                        selected_student = st.selectbox(
                            "Student ID",
                            options=students
                        )

                        presentation_options = {
                            f"{row[0]} - {row[1]}": (row[0], row[1])
                            for row in presentations
                        }

                        selected_presentation = st.selectbox(
                            "Course Presentation",
                            options=list(presentation_options.keys())
                        )

                        selected_module, selected_code = presentation_options[
                            selected_presentation
                        ]

                        studied_credits = st.number_input(
                            "Studied Credits",
                            min_value=0,
                            step=30,
                            value=60
                        )

                        final_result = st.selectbox(
                            "Final Result",
                            options=[
                                "Pass",
                                "Fail",
                                "Withdrawn",
                                "Distinction"
                            ]
                        )

                        selected_lecturer = st.selectbox(
                            "Lecturer ID",
                            options=lecturers
                        )

                        submit_insert = st.form_submit_button(
                            "Insert Enrollment"
                        )

                    # SAVE TO DATABASE
                    if submit_insert:
                        try:
                            date_registration = (
                                int(date_registration_input)
                                if has_date_registration
                                and date_registration_input.strip() != ""
                                else None
                            )

                            date_unregistration = (
                                int(date_unregistration_input)
                                if has_date_unregistration
                                and date_unregistration_input.strip() != ""
                                else None
                            )

                            conn = get_connection()
                            cursor = conn.cursor()

                            cursor.execute("""
                                INSERT INTO enrollment (
                                    code_module,
                                    code_presentation,
                                    id_student,
                                    studied_credits,
                                    final_result,
                                    date_registration,
                                    date_unregistration,
                                    lecturer_id
                                )
                                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                            """, (
                                selected_module,
                                selected_code,
                                selected_student,
                                studied_credits,
                                final_result,
                                date_registration,
                                date_unregistration,
                                selected_lecturer
                            ))

                            conn.commit()
                            cursor.close()
                            conn.close()

                            st.session_state.enrollment_insert_success = True
                            st.rerun()

                        except ValueError:
                            st.error(
                                "Please enter a valid number for the date."
                            )

                        except mysql.connector.Error as err:
                            st.error(f"Database error: {err}")

                else:
                    st.warning(
                        "Please make sure Student, Course Presentation, "
                        "and Lecturer records are available."
                    )

            except mysql.connector.Error as err:
                st.error(f"Database error: {err}")

            # SUCCESS MESSAGE
            if st.session_state.get(
                "enrollment_insert_success", False
            ):
                st.success("Enrollment successfully inserted!")

                if st.button(
                    "Close message",
                    key="close_enrollment_insert_message"
                ):
                    st.session_state.enrollment_insert_success = False
                    st.rerun()

            
            # =================================
            # UPDATE ENROLLMENT
            # =================================

            st.divider()
            st.subheader("✏️ Update Enrollment")

            try:
                conn = get_connection()
                cursor = conn.cursor()

                cursor.execute("""
                    SELECT
                        code_module,
                        code_presentation,
                        id_student,
                        studied_credits,
                        final_result,
                        date_registration,
                        date_unregistration,
                        lecturer_id
                    FROM enrollment
                    ORDER BY code_module, code_presentation, id_student
                """)

                enrollments = cursor.fetchall()

                cursor.close()
                conn.close()

                if enrollments:

                    enrollment_options = {
                        f"{row[0]} - {row[1]} - Student {row[2]}":
                        (row[0], row[1], row[2])
                        for row in enrollments
                    }

                    selected_enrollment = st.selectbox(
                        "Select Enrollment to Update",
                        options=list(enrollment_options.keys()),
                        key="update_enrollment_select"
                    )

                    selected_module, selected_code, selected_student = (
                        enrollment_options[selected_enrollment]
                    )

                    conn = get_connection()
                    cursor = conn.cursor()

                    cursor.execute("""
                        SELECT
                            studied_credits,
                            final_result,
                            date_registration,
                            date_unregistration,
                            lecturer_id
                        FROM enrollment
                        WHERE code_module = %s
                        AND code_presentation = %s
                        AND id_student = %s
                    """, (
                        selected_module,
                        selected_code,
                        selected_student
                    ))

                    enrollment_data = cursor.fetchone()

                    cursor.execute("""
                        SELECT lecturer_id
                        FROM lecturer
                        ORDER BY lecturer_id
                    """)

                    lecturers = [row[0] for row in cursor.fetchall()]

                    cursor.close()
                    conn.close()

                    if enrollment_data and lecturers:

                        credits, result, registration, unregistration, lecturer = enrollment_data

                        # DATE REGISTRATION CHECKBOX
                        has_registration = st.checkbox(
                            "Has Date Registration?",
                            value=registration is not None,
                            key=f"update_reg_{selected_module}_{selected_code}_{selected_student}"
                        )

                        # DATE UNREGISTRATION CHECKBOX
                        has_unregistration = st.checkbox(
                            "Has Date Unregistration?",
                            value=unregistration is not None,
                            key=f"update_unreg_{selected_module}_{selected_code}_{selected_student}"
                        )

                        # DATE INPUTS
                        registration_input = None
                        unregistration_input = None

                        if has_registration:
                            registration_input = st.text_input(
                                "Date Registration",
                                value=str(registration) if registration is not None else "",
                                placeholder="Example: -50",
                                key=f"update_reg_input_{selected_module}_{selected_code}_{selected_student}"
                            )

                        if has_unregistration:
                            unregistration_input = st.text_input(
                                "Date Unregistration",
                                value=str(unregistration) if unregistration is not None else "",
                                placeholder="Example: 12",
                                key=f"update_unreg_input_{selected_module}_{selected_code}_{selected_student}"
                            )

                        # UPDATE FORM
                        with st.form("update_enrollment_form"):

                            new_credits = st.number_input(
                                "Studied Credits",
                                min_value=0,
                                value=int(credits) if credits is not None else 0,
                                step=30
                            )

                            result_options = [
                                "Pass",
                                "Fail",
                                "Withdrawn",
                                "Distinction"
                            ]

                            new_result = st.selectbox(
                                "Final Result",
                                options=result_options,
                                index=(
                                    result_options.index(result)
                                    if result in result_options
                                    else 0
                                )
                            )

                            new_lecturer = st.selectbox(
                                "Lecturer ID",
                                options=lecturers,
                                index=(
                                    lecturers.index(lecturer)
                                    if lecturer in lecturers
                                    else 0
                                )
                            )

                            submit_update = st.form_submit_button(
                                "Update Enrollment"
                            )

                        # SAVE UPDATE
                        if submit_update:
                            try:
                                new_registration = (
                                    int(registration_input)
                                    if has_registration
                                    and registration_input.strip() != ""
                                    else None
                                )

                                new_unregistration = (
                                    int(unregistration_input)
                                    if has_unregistration
                                    and unregistration_input.strip() != ""
                                    else None
                                )

                                conn = get_connection()
                                cursor = conn.cursor()

                                cursor.execute("""
                                    UPDATE enrollment
                                    SET studied_credits = %s,
                                        final_result = %s,
                                        date_registration = %s,
                                        date_unregistration = %s,
                                        lecturer_id = %s
                                    WHERE code_module = %s
                                    AND code_presentation = %s
                                    AND id_student = %s
                                """, (
                                    new_credits,
                                    new_result,
                                    new_registration,
                                    new_unregistration,
                                    new_lecturer,
                                    selected_module,
                                    selected_code,
                                    selected_student
                                ))

                                conn.commit()
                                cursor.close()
                                conn.close()

                                st.session_state.enrollment_update_success = True
                                st.rerun()

                            except ValueError:
                                st.error(
                                    "Please enter a valid number for the date."
                                )

                            except mysql.connector.Error as err:
                                st.error(f"Database error: {err}")

                else:
                    st.info("No enrollment records available.")

            except mysql.connector.Error as err:
                st.error(f"Database error: {err}")

            # SUCCESS MESSAGE
            if st.session_state.get(
                "enrollment_update_success", False
            ):
                st.success("Enrollment successfully updated!")

                if st.button(
                    "Close message",
                    key="close_enrollment_update_message"
                ):
                    st.session_state.enrollment_update_success = False
                    st.rerun()

            
            # =================================
            # DELETE ENROLLMENT
            # =================================

            st.divider()
            st.subheader("🗑️ Delete Enrollment")

            try:
                conn = get_connection()
                cursor = conn.cursor()

                cursor.execute("""
                    SELECT
                        code_module,
                        code_presentation,
                        id_student
                    FROM enrollment
                    ORDER BY code_module, code_presentation, id_student
                """)

                enrollments = cursor.fetchall()

                cursor.close()
                conn.close()

                if enrollments:

                    enrollment_options = {
                        f"{row[0]} - {row[1]} - Student {row[2]}":
                        (row[0], row[1], row[2])
                        for row in enrollments
                    }

                    selected_enrollment_delete = st.selectbox(
                        "Select Enrollment to Delete",
                        options=list(enrollment_options.keys()),
                        key="delete_enrollment_select"
                    )

                    selected_module, selected_code, selected_student = (
                        enrollment_options[selected_enrollment_delete]
                    )

                    confirm_delete = st.checkbox(
                        "I confirm that I want to delete this enrollment.",
                        key="confirm_delete_enrollment"
                    )

                    if st.button("Delete Enrollment"):

                        if confirm_delete:

                            conn = get_connection()
                            cursor = conn.cursor()

                            cursor.execute("""
                                SELECT COUNT(*)
                                FROM assessment_result
                                WHERE code_module = %s
                                AND code_presentation = %s
                                AND id_student = %s
                            """, (
                                selected_module,
                                selected_code,
                                selected_student
                            ))

                            result_count = cursor.fetchone()[0]

                            if result_count > 0:
                                cursor.close()
                                conn.close()

                                st.warning(
                                    "Cannot delete this enrollment because "
                                    "related assessment result records exist."
                                )

                            else:
                                cursor.execute("""
                                    DELETE FROM enrollment
                                    WHERE code_module = %s
                                    AND code_presentation = %s
                                    AND id_student = %s
                                """, (
                                    selected_module,
                                    selected_code,
                                    selected_student
                                ))

                                conn.commit()
                                cursor.close()
                                conn.close()

                                st.session_state.enrollment_delete_success = True
                                st.rerun()

                        else:
                            st.warning(
                                "Please confirm before deleting."
                            )

                else:
                    st.info("No enrollment records available.")

            except mysql.connector.Error as err:
                st.error(f"Database error: {err}")

            # SUCCESS MESSAGE
            if st.session_state.get(
                "enrollment_delete_success", False
            ):
                st.success("Enrollment successfully deleted!")

                if st.button(
                    "Close message",
                    key="close_enrollment_delete_message"
                ):
                    st.session_state.enrollment_delete_success = False
                    st.rerun()


        elif selected_table == "assessment_result":

            # =================================
            # INSERT ASSESSMENT RESULT
            # =================================

            st.divider()
            st.subheader("➕ Insert Assessment Result")

            try:
                conn = get_connection()
                cursor = conn.cursor()

                cursor.execute("""
                    SELECT
                        e.code_module,
                        e.code_presentation,
                        e.id_student
                    FROM enrollment e
                    LEFT JOIN assessment_result ar
                        ON e.code_module = ar.code_module
                        AND e.code_presentation = ar.code_presentation
                        AND e.id_student = ar.id_student
                    WHERE ar.id_student IS NULL
                    ORDER BY e.code_module, e.code_presentation, e.id_student
                """)

                enrollments = cursor.fetchall()

                cursor.close()
                conn.close()

                if enrollments:

                    enrollment_options = {
                        f"{row[0]} - {row[1]} - Student {row[2]}":
                        (row[0], row[1], row[2])
                        for row in enrollments
                    }

                    with st.form("insert_assessment_result_form"):

                        st.markdown("**Enrollment Information**")

                        selected_enrollment = st.selectbox(
                            "Select Enrollment",
                            options=list(enrollment_options.keys())
                        )

                        selected_module, selected_code, selected_student = (
                            enrollment_options[selected_enrollment]
                        )

                        st.divider()
                        st.markdown("**Assessment Information**")

                        avg_score = st.text_input(
                            "Average Score",
                            placeholder="Example: 82"
                        )

                        weighted_score_sum = st.text_input(
                            "Weighted Score Sum",
                            placeholder="Example: 82.4"
                        )

                        n_tma = st.text_input(
                            "Number of TMA",
                            placeholder="Example: 5"
                        )

                        avg_score_tma = st.text_input(
                            "Average Score TMA",
                            placeholder="Example: 82"
                        )

                        n_cma = st.text_input(
                            "Number of CMA",
                            placeholder="Example: 0"
                        )

                        avg_score_cma = st.text_input(
                            "Average Score CMA",
                            placeholder="Example: 83.5"
                        )

                        n_exam = st.text_input(
                            "Number of Exam",
                            placeholder="Example: 1"
                        )

                        avg_score_exam = st.text_input(
                            "Average Score Exam",
                            placeholder="Example: 54"
                        )

                        submit_insert = st.form_submit_button(
                            "Insert Assessment Result"
                        )

                    if submit_insert:

                        try:
                            # Convert optional decimal values
                            def optional_float(value):
                                return (
                                    float(value.strip())
                                    if value.strip() != ""
                                    else None
                                )

                            # Convert optional integer values
                            def optional_int(value):
                                return (
                                    int(value.strip())
                                    if value.strip() != ""
                                    else None
                                )

                            new_avg_score = optional_float(avg_score)
                            new_weighted_score_sum = optional_float(
                                weighted_score_sum
                            )
                            new_n_tma = optional_int(n_tma)
                            new_avg_score_tma = optional_float(avg_score_tma)
                            new_n_cma = optional_int(n_cma)
                            new_avg_score_cma = optional_float(avg_score_cma)
                            new_n_exam = optional_int(n_exam)
                            new_avg_score_exam = optional_float(avg_score_exam)

                            conn = get_connection()
                            cursor = conn.cursor()

                            cursor.execute("""
                                INSERT INTO assessment_result (
                                    code_module,
                                    code_presentation,
                                    id_student,
                                    avg_score,
                                    weighted_score_sum,
                                    n_tma,
                                    avg_score_tma,
                                    n_cma,
                                    avg_score_cma,
                                    n_exam,
                                    avg_score_exam
                                )
                                VALUES (
                                    %s, %s, %s, %s, %s, %s,
                                    %s, %s, %s, %s, %s
                                )
                            """, (
                                selected_module,
                                selected_code,
                                selected_student,
                                new_avg_score,
                                new_weighted_score_sum,
                                new_n_tma,
                                new_avg_score_tma,
                                new_n_cma,
                                new_avg_score_cma,
                                new_n_exam,
                                new_avg_score_exam
                            ))

                            conn.commit()
                            cursor.close()
                            conn.close()

                            st.session_state.assessment_insert_success = True
                            st.rerun()

                        except ValueError:
                            st.error(
                                "Please enter valid numeric values. "
                                "Use whole numbers for TMA, CMA, and Exam."
                            )

                        except mysql.connector.Error as err:
                            st.error(f"Database error: {err}")

                else:
                    st.warning(
                        "No enrollment records available. "
                        "Please insert Enrollment first."
                    )

            except mysql.connector.Error as err:
                st.error(f"Database error: {err}")

            # SUCCESS MESSAGE
            if st.session_state.get(
                "assessment_insert_success", False
            ):
                st.success("Assessment Result successfully inserted!")

                if st.button(
                    "Close message",
                    key="close_assessment_insert_message"
                ):
                    st.session_state.assessment_insert_success = False
                    st.rerun()


            # =================================
            # UPDATE ASSESSMENT RESULT
            # =================================

            st.divider()
            st.subheader("✏️ Update Assessment Result")

            try:
                conn = get_connection()
                cursor = conn.cursor()

                cursor.execute("""
                    SELECT
                        code_module,
                        code_presentation,
                        id_student,
                        avg_score,
                        weighted_score_sum,
                        n_tma,
                        avg_score_tma,
                        n_cma,
                        avg_score_cma,
                        n_exam,
                        avg_score_exam
                    FROM assessment_result
                    ORDER BY code_module, code_presentation, id_student
                """)

                assessment_records = cursor.fetchall()

                cursor.close()
                conn.close()

                if assessment_records:

                    assessment_options = {
                        f"{row[0]} - {row[1]} - Student {row[2]}":
                        (row[0], row[1], row[2])
                        for row in assessment_records
                    }

                    selected_assessment = st.selectbox(
                        "Select Assessment Result to Update",
                        options=list(assessment_options.keys()),
                        key="update_assessment_select"
                    )

                    selected_module, selected_code, selected_student = (
                        assessment_options[selected_assessment]
                    )

                    conn = get_connection()
                    cursor = conn.cursor()

                    cursor.execute("""
                        SELECT
                            avg_score,
                            weighted_score_sum,
                            n_tma,
                            avg_score_tma,
                            n_cma,
                            avg_score_cma,
                            n_exam,
                            avg_score_exam
                        FROM assessment_result
                        WHERE code_module = %s
                        AND code_presentation = %s
                        AND id_student = %s
                    """, (
                        selected_module,
                        selected_code,
                        selected_student
                    ))

                    assessment_data = cursor.fetchone()

                    cursor.close()
                    conn.close()

                    if assessment_data:

                        (
                            old_avg_score,
                            old_weighted_score_sum,
                            old_n_tma,
                            old_avg_score_tma,
                            old_n_cma,
                            old_avg_score_cma,
                            old_n_exam,
                            old_avg_score_exam
                        ) = assessment_data

                        with st.form("update_assessment_result_form"):

                            st.markdown("**Enrollment Information**")

                            st.write(f"Course Module: {selected_module}")
                            st.write(f"Course Presentation: {selected_code}")
                            st.write(f"Student ID: {selected_student}")

                            st.divider()
                            st.markdown("**Assessment Information**")

                            new_avg_score = st.text_input(
                                "Average Score",
                                value="" if old_avg_score is None else str(old_avg_score)
                            )

                            new_weighted_score_sum = st.text_input(
                                "Weighted Score Sum",
                                value="" if old_weighted_score_sum is None else str(old_weighted_score_sum)
                            )

                            new_n_tma = st.text_input(
                                "Number of TMA",
                                value="" if old_n_tma is None else str(old_n_tma)
                            )

                            new_avg_score_tma = st.text_input(
                                "Average Score TMA",
                                value="" if old_avg_score_tma is None else str(old_avg_score_tma)
                            )

                            new_n_cma = st.text_input(
                                "Number of CMA",
                                value="" if old_n_cma is None else str(old_n_cma)
                            )

                            new_avg_score_cma = st.text_input(
                                "Average Score CMA",
                                value="" if old_avg_score_cma is None else str(old_avg_score_cma)
                            )

                            new_n_exam = st.text_input(
                                "Number of Exam",
                                value="" if old_n_exam is None else str(old_n_exam)
                            )

                            new_avg_score_exam = st.text_input(
                                "Average Score Exam",
                                value="" if old_avg_score_exam is None else str(old_avg_score_exam)
                            )

                            submit_update = st.form_submit_button(
                                "Update Assessment Result"
                            )

                        if submit_update:

                            try:
                                def optional_float(value):
                                    return (
                                        float(value.strip())
                                        if value.strip() != ""
                                        else None
                                    )

                                def optional_int(value):
                                    return (
                                        int(value.strip())
                                        if value.strip() != ""
                                        else None
                                    )

                                values = (
                                    optional_float(new_avg_score),
                                    optional_float(new_weighted_score_sum),
                                    optional_int(new_n_tma),
                                    optional_float(new_avg_score_tma),
                                    optional_int(new_n_cma),
                                    optional_float(new_avg_score_cma),
                                    optional_int(new_n_exam),
                                    optional_float(new_avg_score_exam)
                                )

                                conn = get_connection()
                                cursor = conn.cursor()

                                cursor.execute("""
                                    UPDATE assessment_result
                                    SET avg_score = %s,
                                        weighted_score_sum = %s,
                                        n_tma = %s,
                                        avg_score_tma = %s,
                                        n_cma = %s,
                                        avg_score_cma = %s,
                                        n_exam = %s,
                                        avg_score_exam = %s
                                    WHERE code_module = %s
                                    AND code_presentation = %s
                                    AND id_student = %s
                                """, values + (
                                    selected_module,
                                    selected_code,
                                    selected_student
                                ))

                                conn.commit()
                                cursor.close()
                                conn.close()

                                st.session_state.assessment_update_success = True
                                st.rerun()

                            except ValueError:
                                st.error(
                                    "Please enter valid numeric values. "
                                    "TMA, CMA, and Exam must be whole numbers."
                                )

                            except mysql.connector.Error as err:
                                st.error(f"Database error: {err}")

                else:
                    st.info("No assessment result records available.")

            except mysql.connector.Error as err:
                st.error(f"Database error: {err}")

            # SUCCESS MESSAGE
            if st.session_state.get(
                "assessment_update_success", False
            ):
                st.success("Assessment Result successfully updated!")

                if st.button(
                    "Close message",
                    key="close_assessment_update_message"
                ):
                    st.session_state.assessment_update_success = False
                    st.rerun()


            # =================================
            # DELETE ASSESSMENT RESULT
            # =================================

            st.divider()
            st.subheader("🗑️ Delete Assessment Result")

            try:
                conn = get_connection()
                cursor = conn.cursor()

                cursor.execute("""
                    SELECT
                        code_module,
                        code_presentation,
                        id_student
                    FROM assessment_result
                    ORDER BY code_module, code_presentation, id_student
                """)

                assessment_records = cursor.fetchall()

                cursor.close()
                conn.close()

                if assessment_records:

                    assessment_options = {
                        f"{row[0]} - {row[1]} - Student {row[2]}":
                        (row[0], row[1], row[2])
                        for row in assessment_records
                    }

                    selected_assessment_delete = st.selectbox(
                        "Select Assessment Result to Delete",
                        options=list(assessment_options.keys()),
                        key="delete_assessment_select"
                    )

                    selected_module, selected_code, selected_student = (
                        assessment_options[selected_assessment_delete]
                    )

                    confirm_delete = st.checkbox(
                        "I confirm that I want to delete this assessment result.",
                        key="confirm_delete_assessment"
                    )

                    if st.button("Delete Assessment Result"):

                        if confirm_delete:

                            conn = get_connection()
                            cursor = conn.cursor()

                            cursor.execute("""
                                DELETE FROM assessment_result
                                WHERE code_module = %s
                                AND code_presentation = %s
                                AND id_student = %s
                            """, (
                                selected_module,
                                selected_code,
                                selected_student
                            ))

                            conn.commit()
                            cursor.close()
                            conn.close()

                            st.session_state.assessment_delete_success = True
                            st.rerun()

                        else:
                            st.warning(
                                "Please confirm before deleting."
                            )

                else:
                    st.info("No assessment result records available.")

            except mysql.connector.Error as err:
                st.error(f"Database error: {err}")

            # SUCCESS MESSAGE
            if st.session_state.get(
                "assessment_delete_success", False
            ):
                st.success("Assessment Result successfully deleted!")

                if st.button(
                    "Close message",
                    key="close_assessment_delete_message"
                ):
                    st.session_state.assessment_delete_success = False
                    st.rerun()

            


    # =================================
    # STUDENT DASHBOARD
    # =================================

    elif user["role"] == "Student":

        st.title("🎓 Student Dashboard")
        st.caption("Welcome to your academic overview.")

        student_id = user["id_student"]

        if student_id is None:
            st.error("This account is not linked to a student record.")

        else:
            try:
                conn = get_connection()
                cursor = conn.cursor(dictionary=True)

                cursor.execute("""
                    SELECT *
                    FROM student
                    WHERE id_student = %s
                """, (student_id,))

                student = cursor.fetchone()

                if student:

                    # GET ENROLLMENTS AND RESULTS
                    cursor.execute("""
                        SELECT
                            e.code_module,
                            e.code_presentation,
                            l.lecturer_name,
                            e.final_result,
                            a.avg_score,
                            a.avg_score_exam
                        FROM enrollment e
                        LEFT JOIN lecturer l
                            ON e.lecturer_id = l.lecturer_id
                        LEFT JOIN assessment_result a
                            ON e.code_module = a.code_module
                            AND e.code_presentation = a.code_presentation
                            AND e.id_student = a.id_student
                        WHERE e.id_student = %s
                    """, (student_id,))

                    results = cursor.fetchall()

                    # SUMMARY CARDS
                    st.subheader("Academic Overview")

                    total_enrollments = len(results)

                    scores = [
                        row["avg_score"]
                        for row in results
                        if row["avg_score"] is not None
                    ]

                    average_score = (
                        sum(scores) / len(scores)
                        if scores else None
                    )

                    col1, col2 = st.columns(2)

                    with col1:
                        st.metric(
                            "Total Enrollments",
                            total_enrollments
                        )

                    with col2:
                        st.metric(
                            "Average Score",
                            f"{average_score:.1f}"
                            if average_score is not None
                            else "N/A"
                        )

                    st.divider()

                    # STUDENT PROFILE
                    st.subheader("👤 My Profile")

                    with st.container(border=True):

                        col1, col2 = st.columns(2)

                        with col1:
                            st.write("**Student ID**")
                            st.write(student["id_student"])

                            st.write("**Gender**")
                            st.write(student["gender"])

                        with col2:
                            st.write("**Highest Education**")
                            st.write(student["highest_education"])

                            st.write("**Age Band**")
                            st.write(student["age_band"])

                    st.divider()

                    # ACADEMIC RECORDS
                    st.subheader("📚 My Enrollments and Results")

                    if results:

                        st.dataframe(
                            results,
                            use_container_width=True,
                            hide_index=True
                        )

                    else:
                        st.info("You do not have any enrollment records yet.")

                else:
                    st.warning("Student record not found.")

                cursor.close()
                conn.close()

            except mysql.connector.Error as err:
                st.error(f"Database error: {err}")
