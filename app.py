
import streamlit as st
import mysql.connector
import hashlib
import pandas as pd
import html


# =====================================
# PAGE CONFIGURATION
# =====================================

st.set_page_config(
    page_title="Gradify Management System",
    page_icon="🎓",
    layout="wide"
)

# =====================================
# CUSTOM DARK EARTHY THEME
# =====================================

# =====================================
# CUSTOM ELEGANT PASTEL THEME
# =====================================

st.markdown("""
<style>
:root {
    --ivory: #F2EEE8;
    --ink: #45434A;
    --muted: #77737A;
    --blue: #737D8C;
    --rose: #D4B9B5;
    --sage: #C1C9BD;
    --champagne: #D8C7AD;
    --lavender: #C4BDCE;
    --line: #DED8D0;
}

/* MAIN BACKGROUND */
.stApp {
    background: var(--ivory);
    color: var(--ink);
}

.block-container {
    padding-top: 1.8rem;
    padding-bottom: 3rem;
    max-width: 1500px;
}

[data-testid="stHeader"] {
    background: rgba(242, 238, 232, 0.92);
}

/* SIDEBAR */
[data-testid="stSidebar"] {
    background: #C9D5D5;
}

[data-testid="stSidebar"] * {
    color: #45545A !important;
}

/* TEXT */
h1, h2, h3 {
    color: var(--ink) !important;
    letter-spacing: -0.02em;
}

p, label, [data-testid="stMarkdownContainer"] {
    color: var(--ink);
}

.stCaption,
[data-testid="stCaptionContainer"] {
    color: var(--muted) !important;
}

/* METRIC CARDS */
[data-testid="stMetric"] {
    border: 1px solid rgba(69,67,74,.07);
    border-radius: 16px;
    padding: 18px 20px;
    box-shadow: 0 3px 12px rgba(69,67,74,.045);
}

/* STUDENTS - DUSTY ROSE */
[data-testid="stHorizontalBlock"] > div:nth-child(1) [data-testid="stMetric"] {
    background: #E7D5D2 !important;
}

/* LECTURERS - SAGE */
[data-testid="stHorizontalBlock"] > div:nth-child(2) [data-testid="stMetric"] {
    background: #DCE2D8 !important;
}

/* COURSES - CHAMPAGNE */
[data-testid="stHorizontalBlock"] > div:nth-child(3) [data-testid="stMetric"] {
    background: #E8DDCD !important;
}

/* ENROLLMENTS - LAVENDER */
[data-testid="stHorizontalBlock"] > div:nth-child(4) [data-testid="stMetric"] {
    background: #DED8E5 !important;
}

[data-testid="stMetricLabel"] p {
    color: #5C5860 !important;
    font-weight: 600;
}

[data-testid="stMetricValue"] {
    color: #45434A !important;
}

/* CONTAINERS */
[data-testid="stVerticalBlockBorderWrapper"] {
    background: rgba(255,255,255,.42);
    border: 1px solid var(--line);
    border-radius: 16px;
}

/* TABLE */
[data-testid="stDataFrame"] {
    border: 1px solid var(--line);
    border-radius: 12px;
}

/* INPUTS */
.stTextInput input,
.stNumberInput input,
.stSelectbox div[data-baseweb="select"],
.stTextArea textarea {
    background: #FBF9F6;
    color: var(--ink);
    border: 1px solid #D8D1C9;
    border-radius: 9px;
}

/* BUTTONS */
.stButton button,
.stFormSubmitButton button {
    background: var(--blue);
    color: #FFFFFF !important;
    border: 1px solid var(--blue);
    border-radius: 9px;
    font-weight: 600;
}

.stButton button:hover,
.stFormSubmitButton button:hover {
    background: #626D7C;
    border-color: #626D7C;
    color: #FFFFFF !important;
}

/* ALERTS */
[data-testid="stAlert"] {
    border-radius: 10px;
}

div[data-testid="stAlert"][kind="success"] {
    background: #E2E9DF;
    border: 1px solid #C1CDBB;
}

div[data-testid="stAlert"][kind="warning"] {
    background: #F0E6D8;
    border: 1px solid #D8C7AD;
}

/* DIVIDER */
hr {
    border-color: var(--line);
}

/* DASHBOARD BANNER */
.dashboard-banner {
    background: linear-gradient(
        115deg,
        #B9B0C5 0%,
        #D1C7D8 100%
    );
    padding: 27px 30px;
    border-radius: 17px;
    margin-bottom: 24px;
    box-shadow: 0 5px 18px rgba(69,67,74,.10);
}

.dashboard-banner h1 {
    color: #FFFFFF !important;
    margin: 0 0 6px 0;
    font-family: Georgia, serif;
}

.dashboard-banner p {
    color: #F0EDF0 !important;
    margin: 0;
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
            <h1>🎓 Gradify Management System</h1>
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
            Gradify Management System | Academic Management
        </div>
        """,
        unsafe_allow_html=True
    )


# =====================================
# DASHBOARD
# =====================================

else:

    user = st.session_state.user

    st.sidebar.title("🎓 Gradify Management System")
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
        st.markdown("""
        <div class="dashboard-banner">
        <p style="font-size: 11px; letter-spacing: 2px; font-weight: 600; margin-bottom: 8px;">
        OVERVIEW
        </p>

        <h1 style="color: #FFFFFF !important; margin-bottom: 6px;">
        Admin Dashboard 
        </h1>

        <p style="color: #F0EDF0; margin: 0;">
        Manage students, courses, enrollments, and academic activities in one place.
        </p>
        </div>
        """, unsafe_allow_html=True)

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
            st.subheader("Database Overview")
            st.caption("Overview of academic records in the database.")

            summary_tables = [
                ("Students", "student"),
                ("Lecturers", "lecturer"),
                ("Courses", "course_presentation"),
                ("Enrollments", "enrollment")
            ]

            cols = st.columns(4)

            for i, (label, table) in enumerate(summary_tables):

                cursor.execute(
                    f"SELECT COUNT(*) FROM `{table}`"
                )

                total = cursor.fetchone()[0]

                with cols[i]:
                    st.metric(
                        label=label,
                        value=total
                    )

            st.divider()

            # ENROLLMENT CHARTS
            cursor.execute("""
                SELECT code_module, COUNT(*) AS total_enrollment
                FROM enrollment
                GROUP BY code_module
                ORDER BY code_module
            """)

            enrollment_data = cursor.fetchall()

            if enrollment_data:
                chart_df = pd.DataFrame(
                    enrollment_data,
                    columns=["Course", "Total Enrollment"]
                )

                # CREATE TWO COLUMNS
                chart_col1, chart_col2 = st.columns(2)

                
                # ENROLLMENT BY COURSE
                with chart_col1:
                    st.subheader("Enrollment by Course")
                    st.caption("Number of enrollments for each course.")

                    st.vega_lite_chart(
                        chart_df,
                        {
                            "mark": {
                                "type": "bar",
                                "color": "#B9A6BC",
                                "cornerRadiusEnd": 5
                            },
                            "encoding": {
                                "x": {
                                    "field": "Course",
                                    "type": "nominal",
                                    "axis": {"title": "Course"}
                                },
                                "y": {
                                    "field": "Total Enrollment",
                                    "type": "quantitative",
                                    "axis": {"title": "Total Enrollment"}
                                },
                                "tooltip": [
                                    {"field": "Course", "type": "nominal"},
                                    {"field": "Total Enrollment", "type": "quantitative"}
                                ]
                            },
                            "config": {
                                "background": "#F3F0EA",
                                "view": {
                                    "fill": "#F3F0EA",
                                    "stroke": None
                                }
                            }
                        },
                        use_container_width=True
                    )


                
                # ENROLLMENT DISTRIBUTION
                with chart_col2:
                    st.subheader("Enrollment Distribution")
                    st.caption("Distribution across courses.")

                    st.vega_lite_chart(
                        chart_df,
                        {
                            "mark": {
                                "type": "arc",
                                "innerRadius": 65
                            },
                            "encoding": {
                                "theta": {
                                    "field": "Total Enrollment",
                                    "type": "quantitative"
                                },
                                "color": {
                                    "field": "Course",
                                    "type": "nominal",
                                    "scale": {
                                        "range": [
                                            "#C9B5B8",
                                            "#B8C5B5",
                                            "#DCCBAF",
                                            "#BDB2C9",
                                            "#D5C4B7",
                                            "#AEBBC8"
                                        ]
                                    },
                                    "legend": {
                                        "orient": "bottom"
                                    }
                                },
                                "tooltip": [
                                    {
                                        "field": "Course",
                                        "type": "nominal"
                                    },
                                    {
                                        "field": "Total Enrollment",
                                        "type": "quantitative"
                                    }
                                ]
                            },
                            "config": {
                                "background": "#F3F0EA",
                                "view": {
                                    "fill": "#F3F0EA",
                                    "stroke": None
                                }
                            }
                        },
                        use_container_width=True
                    )


            else:
                st.info("No enrollment data available.")
            # DATABASE MANAGEMENT
            st.markdown("""
            <div style="
                background-color: #DCE2D8;
                padding: 20px 24px;
                border-radius: 12px;
                margin-bottom: 18px;
                border-left: 5px solid #8D9A8A;
            ">
                <h2 style="color: #45434A; margin: 0;">
                    🗄️ Database Management
                </h2>
                <p style="color: #77737A; margin: 6px 0 0 0;">
                    Browse and manage academic records in your database.
                </p>
            </div>
            """, unsafe_allow_html=True)

            with st.container(border=True):

                st.markdown("##### Select Database Table")

                selected_table = st.selectbox(
                    "Choose a table",
                    tables,
                    format_func=lambda x: x.replace("_", " ").title(),
                    label_visibility="collapsed"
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

                col1, col2 = st.columns([3, 1])

                with col1:
                    st.markdown(
                        f"**{selected_table.replace('_', ' ').title()} Records**"
                    )

                with col2:
                    st.caption(f"Total records: {len(data)}")

                display_data = [
                    {
                        key: ("—" if value is None else value)
                        for key, value in row.items()
                    }
                    for row in data
                ]

                # Convert records into a styled DataFrame
                df = pd.DataFrame(display_data)

                table_html = f"""
                <div class="table-wrapper">
                    {df.to_html(
                        index=False,
                        escape=True,
                        classes="student-table",
                        border=0
                    )}
                </div>
                """

                st.markdown("""
                <style>
                .table-wrapper {
                    width: 100%;
                    max-width: 100%;
                    overflow-x: auto;
                    border-radius: 10px;
                }

                .student-table {
                    width: 100%;
                    min-width: 1200px;
                    border-collapse: collapse;
                    border-radius: 10px;
                    overflow: hidden;
                    white-space: nowrap;
                }

                .student-table th {
                    background-color: #DCE2D8;
                    color: #45434A;
                    font-weight: 600;
                    padding: 13px;
                    text-align: left;
                    border: 1px solid #E2DDD5;
                }

                .student-table td {
                    background-color: #F2EEE8;
                    color: #45434A;
                    padding: 12px;
                    border: 1px solid #E2DDD5;
                }

                .student-table tbody tr:hover td {
                    background-color: #EAE5DE;
                }
                </style>
                """, unsafe_allow_html=True)

                st.markdown(table_html, unsafe_allow_html=True)

            cursor.close()
            conn.close()

        except mysql.connector.Error as err:
            st.error(f"Database error: {err}")

        # =================================
        # INSERT STUDENT
        # =================================

        if selected_table == "student":

            st.divider()

            st.subheader("Student Management")
            st.caption("Add, update, or remove student records.")

            with st.container(border=True):

                student_action = st.selectbox(
                    "Choose Student Action",
                    ["Insert Student", "Update Student", "Delete Student"]
                )
            if student_action == "Insert Student":

                st.markdown("""
                <div style="
                    background-color: #DCE2D8;
                    padding: 14px 18px;
                    border-radius: 10px;
                    margin: 15px 0;
                    border-left: 5px solid #8D9A8A;
                ">
                    <h3 style="color: #45434A; margin: 0;">
                        ➕ Insert New Student
                    </h3>
                    <p style="color: #77737A; margin: 5px 0 0 0;">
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

            elif student_action == "Update Student":
            
                # =================================
                # UPDATE STUDENT
                # =================================

                st.markdown("""
                <div style="
                    background-color: #DCE2D8;
                    padding: 14px 18px;
                    border-radius: 10px;
                    margin: 15px 0;
                    border-left: 5px solid #8D9A8A;
                ">
                    <h3 style="color: #45434A; margin: 0;">
                        ✏️ Update Student
                    </h3>
                    <p style="color: #77737A; margin: 5px 0 0 0;">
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

            elif student_action == "Delete Student":
                # =================================
                # DELETE STUDENT
                # =================================

                st.markdown("""
                <div style="
                    background-color: #DCE2D8;
                    padding: 14px 18px;
                    border-radius: 10px;
                    margin: 15px 0;
                    border-left: 5px solid #8D9A8A;
                ">
                    <h3 style="color: #45434A; margin: 0;">
                        🗑️ Delete Student
                    </h3>
                    <p style="color: #77737A; margin: 5px 0 0 0;">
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
                                background-color: #F3E8E3;
                                border: 1px solid #C99A8C;
                                padding: 14px 16px;
                                border-radius: 8px;
                                margin-bottom: 12px;
                            ">
                                <p style="
                                    color: #6B514B;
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
                                            bbackground-color: #F3E8E3;
                                            border: 1px solid #C99A8C;
                                            padding: 14px 16px;
                                            border-radius: 8px;
                                            margin-bottom: 12px;
                                        ">
                                            <p style="
                                                color: #6B514B;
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

            lecturer_action = st.selectbox(
                "Choose Lecturer Action",
                ["Insert Lecturer", "Update Lecturer", "Delete Lecturer"],
                key="lecturer_action"
            )

            if lecturer_action == "Insert Lecturer":
                st.divider()
                st.markdown("""
                <div style="
                    background-color: #DCE2D8;
                    padding: 14px 18px;
                    border-radius: 10px;
                    margin: 15px 0;
                    border-left: 5px solid #8D9A8A;
                ">
                    <h3 style="color: #45434A; margin: 0;">
                        ➕ Insert New Lecturer
                    </h3>
                    <p style="color: #77737A; margin: 6px 0 0 0;">
                        Add a new lecturer record to the database.
                    </p>
                </div>
                """, unsafe_allow_html=True)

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

            elif lecturer_action == "Update Lecturer":
                # =================================
                # UPDATE LECTURER
                # =================================

                st.divider()
                st.markdown("""
                <div style="
                    background-color: #DCE2D8;
                    padding: 14px 18px;
                    border-radius: 10px;
                    margin: 15px 0;
                    border-left: 5px solid #8D9A8A;
                ">
                    <h3 style="color: #45434A; margin: 0;">
                        ✏️ Update Lecturer
                    </h3>
                    <p style="color: #77737A; margin: 6px 0 0 0;">
                        Update existing lecturer information in the database.
                    </p>
                </div>
                """, unsafe_allow_html=True)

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


            elif lecturer_action == "Delete Lecturer":
                # =================================
                # DELETE LECTURER
                # =================================

                st.divider()
                st.markdown("""
                <div style="
                    background-color: #DCE2D8;
                    padding: 14px 18px;
                    border-radius: 10px;
                    margin: 15px 0;
                    border-left: 5px solid #8D9A8A;
                ">
                    <h3 style="color: #45434A; margin: 0;">
                        🗑️ Delete Lecturer
                    </h3>
                    <p style="color: #77737A; margin: 6px 0 0 0;">
                        Remove a lecturer record from the database.
                    </p>
                </div>
                """, unsafe_allow_html=True)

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

            course_action = st.selectbox(
            "Choose Course Presentation Action",
            ["Insert Course Presentation", "Update Course Presentation", "Delete Course Presentation"],
            key="course_presentation_action"
        )
            if course_action == "Insert Course Presentation":
                # =================================
                # INSERT COURSE PRESENTATION
                # =================================

                st.divider()
                st.markdown("""
                <div style="
                    background-color: #DCE2D8;
                    padding: 14px 18px;
                    border-radius: 10px;
                    margin: 15px 0;
                    border-left: 5px solid #8D9A8A;
                ">
                    <h3 style="color: #45434A; margin: 0;">
                        ➕ Insert Course Presentation
                    </h3>
                    <p style="color: #77737A; margin: 6px 0 0 0;">
                        Add a new course presentation record to the database.
                    </p>
                </div>
                """, unsafe_allow_html=True)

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

            elif course_action == "Update Course Presentation":
                # =================================
                # UPDATE COURSE PRESENTATION
                # =================================

                st.divider()
                st.markdown("""
                <div style="
                    background-color: #DCE2D8;
                    padding: 14px 18px;
                    border-radius: 10px;
                    margin: 15px 0;
                    border-left: 5px solid #8D9A8A;
                ">
                    <h3 style="color: #45434A; margin: 0;">
                        ✏️ Update Course Presentation
                    </h3>
                    <p style="color: #77737A; margin: 6px 0 0 0;">
                        Update existing course presentation information in the database.
                    </p>
                </div>
                """, unsafe_allow_html=True)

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

            elif course_action == "Delete Course Presentation":
                # =================================
                # DELETE COURSE PRESENTATION
                # =================================

                st.divider()
                st.markdown("""
                <div style="
                    background-color: #DCE2D8;
                    padding: 14px 18px;
                    border-radius: 10px;
                    margin: 15px 0;
                    border-left: 5px solid #8D9A8A;
                ">
                    <h3 style="color: #45434A; margin: 0;">
                        🗑️ Delete Course Presentation
                    </h3>
                    <p style="color: #77737A; margin: 6px 0 0 0;">
                        Remove a course presentation record from the database.
                    </p>
                </div>
                """, unsafe_allow_html=True)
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

            enrollment_action = st.selectbox(
                "Choose Enrollment Action",
                ["Insert Enrollment", "Update Enrollment", "Delete Enrollment"],
                key="enrollment_action"
            )

            if enrollment_action == "Insert Enrollment":
                # =================================
                # INSERT ENROLLMENT
                # =================================

                st.divider()
                st.markdown("""
                <div style="
                    background-color: #DCE2D8;
                    padding: 14px 18px;
                    border-radius: 10px;
                    margin: 15px 0;
                    border-left: 5px solid #8D9A8A;
                ">
                    <h3 style="color: #45434A; margin: 0;">
                        ➕ Insert Enrollment
                    </h3>
                    <p style="color: #77737A; margin: 6px 0 0 0;">
                        Add a new enrollment record to the database.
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

            elif enrollment_action == "Update Enrollment":
                # =================================
                # UPDATE ENROLLMENT
                # =================================

                st.divider()
                st.markdown("""
                <div style="
                    background-color: #DCE2D8;
                    padding: 14px 18px;
                    border-radius: 10px;
                    margin: 15px 0;
                    border-left: 5px solid #8D9A8A;
                ">
                    <h3 style="color: #45434A; margin: 0;">
                        ✏️ Update Enrollment
                    </h3>
                    <p style="color: #77737A; margin: 6px 0 0 0;">
                        Update existing enrollment information in the database.
                    </p>
                </div>
                """, unsafe_allow_html=True)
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

            elif enrollment_action == "Delete Enrollment":                
                # =================================
                # DELETE ENROLLMENT
                # =================================

                st.divider()
                st.markdown("""
                <div style="
                    background-color: #DCE2D8;
                    padding: 14px 18px;
                    border-radius: 10px;
                    margin: 15px 0;
                    border-left: 5px solid #8D9A8A;
                ">
                    <h3 style="color: #45434A; margin: 0;">
                        🗑️ Delete Enrollment
                    </h3>
                    <p style="color: #77737A; margin: 6px 0 0 0;">
                        Remove an enrollment record from the database.
                    </p>
                </div>
                """, unsafe_allow_html=True)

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

            assessment_action = st.selectbox(
                "Choose Assessment Result Action",
                ["Insert Assessment Result", "Update Assessment Result", "Delete Assessment Result"],
                key="assessment_result_action"
            )
            if assessment_action == "Insert Assessment Result":
                # =================================
                # INSERT ASSESSMENT RESULT
                # =================================

                st.divider()
                st.markdown("""
                <div style="
                    background-color: #DCE2D8;
                    padding: 14px 18px;
                    border-radius: 10px;
                    margin: 15px 0;
                    border-left: 5px solid #8D9A8A;
                ">
                    <h3 style="color: #45434A; margin: 0;">
                        ➕ Insert Assessment Result
                    </h3>
                    <p style="color: #77737A; margin: 6px 0 0 0;">
                        Add a new assessment result record to the database.
                    </p>
                </div>
                """, unsafe_allow_html=True)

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

            elif assessment_action == "Update Assessment Result":
                # =================================
                # UPDATE ASSESSMENT RESULT
                # =================================

                st.divider()
                st.markdown("""
                <div style="
                    background-color: #DCE2D8;
                    padding: 14px 18px;
                    border-radius: 10px;
                    margin: 15px 0;
                    border-left: 5px solid #8D9A8A;
                ">
                    <h3 style="color: #45434A; margin: 0;">
                        ✏️ Update Assessment Result
                    </h3>
                    <p style="color: #77737A; margin: 6px 0 0 0;">
                        Update existing assessment result information in the database.
                    </p>
                </div>
                """, unsafe_allow_html=True)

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

            elif assessment_action == "Delete Assessment Result":
                # =================================
                # DELETE ASSESSMENT RESULT
                # =================================

                st.divider()
                st.markdown("""
                <div style="
                    background-color: #DCE2D8;
                    padding: 14px 18px;
                    border-radius: 10px;
                    margin: 15px 0;
                    border-left: 5px solid #8D9A8A;
                ">
                    <h3 style="color: #45434A; margin: 0;">
                        🗑️ Delete Assessment Result
                    </h3>
                    <p style="color: #77737A; margin: 6px 0 0 0;">
                        Remove an assessment result record from the database.
                    </p>
                </div>
                """, unsafe_allow_html=True)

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

        student_id = user["id_student"]

        # =================================
        # DASHBOARD CSS
        # =================================

        st.html("""
        <style>
        .student-hero {
            background: linear-gradient(120deg, #BDB2C9, #D4C9D9);
            padding: 28px 30px;
            border-radius: 16px;
            margin-bottom: 25px;
            border: 1px solid #C9BCD4;
            box-shadow: 0 5px 15px rgba(80,65,95,0.10);
        }

        .student-hero h1 {
            color: white;
            font-size: 34px;
            font-weight: 750;
            margin: 0;
        }

        .student-hero p {
            color: #F9F6FB;
            font-size: 15px;
            margin: 8px 0 0 0;
        }

        .student-section {
            color: #45566B;
            font-size: 23px;
            font-weight: 700;
            margin: 22px 0 15px 0;
        }

        .student-stat {
            padding: 22px 25px;
            border-radius: 16px;
            min-height: 120px;
            border: 1px solid rgba(100,90,110,0.10);
            box-shadow: 0 4px 12px rgba(80,70,90,0.07);
        }

        .stat-pink {
            background: linear-gradient(135deg, #E9D9DC, #F1E5E5);
        }

        .stat-blue {
            background: linear-gradient(135deg, #DCE2EA, #E8EAF0);
        }

        .stat-label {
            color: #62616A;
            font-size: 14px;
            font-weight: 600;
        }

        .stat-value {
            color: #45566B;
            font-size: 36px;
            font-weight: 750;
            margin-top: 8px;
        }

        .profile-card {
            background: #F8F5F1;
            border: 1px solid #DED5DF;
            border-radius: 16px;
            padding: 25px;
            box-shadow: 0 4px 12px rgba(80,70,90,0.05);
        }

        .profile-layout {
            display: grid;
            grid-template-columns: 130px 1fr 1fr;
            gap: 22px;
            align-items: center;
        }

        .profile-avatar {
            background: #E9E1ED;
            width: 105px;
            height: 105px;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 48px;
        }

        .profile-column {
            border-right: 1px solid #DED5DF;
            padding-right: 18px;
        }

        .profile-column:last-child {
            border-right: none;
        }

        .profile-item {
            margin-bottom: 20px;
        }

        .profile-item:last-child {
            margin-bottom: 0;
        }

        .profile-label {
            color: #62616A;
            font-size: 13px;
            font-weight: 700;
            margin-bottom: 7px;
        }

        .profile-value {
            color: #45566B;
            font-size: 16px;
            font-weight: 600;
        }

        .profile-pill {
            display: inline-block;
            background: #E9E1ED;
            color: #57506A;
            padding: 6px 13px;
            border-radius: 20px;
        }

        .record-wrapper {
            width: 100%;
            overflow-x: auto;
            border: 1px solid #DDD3E2;
            border-radius: 14px;
            box-shadow: 0 4px 12px rgba(80,70,90,0.05);
        }

        .record-table {
            width: 100%;
            min-width: 850px;
            border-collapse: collapse;
            background: #F8F5F1;
            font-size: 14px;
        }

        .record-table th {
            background: #E9E1ED;
            color: #45566B;
            padding: 15px 12px;
            text-align: left;
            font-weight: 700;
            white-space: nowrap;
            border-bottom: 1px solid #D8CDDF;
        }

        .record-table td {
            color: #4D4B53;
            padding: 14px 12px;
            border-bottom: 1px solid #E7DFE7;
            white-space: nowrap;
        }

        .record-table tr:last-child td {
            border-bottom: none;
        }

        .pass-badge {
            display: inline-block;
            background: #DCE2D8;
            color: #53634F;
            padding: 5px 15px;
            border-radius: 20px;
            font-weight: 700;
        }

        .other-badge {
            display: inline-block;
            background: #E9E1ED;
            color: #57506A;
            padding: 5px 15px;
            border-radius: 20px;
            font-weight: 700;
        }

        @media (max-width: 750px) {
            .profile-layout {
                grid-template-columns: 1fr;
            }

            .profile-column {
                border-right: none;
                border-bottom: 1px solid #DED5DF;
                padding-bottom: 15px;
            }
        }
        </style>
        """)

        # =================================
        # HERO BANNER
        # =================================

        st.html("""
        <div class="student-hero">
            <h1>🎓 Student Dashboard </h1>
            <p>Welcome to your academic overview.</p>
        </div>
        """)

        if student_id is None:

            st.error(
                "This account is not linked to a student record."
            )

        else:

            conn = None
            cursor = None

            try:

                conn = get_connection()
                cursor = conn.cursor(dictionary=True)

                # =================================
                # GET STUDENT PROFILE
                # =================================

                cursor.execute("""
                    SELECT *
                    FROM student
                    WHERE id_student = %s
                """, (student_id,))

                student = cursor.fetchone()

                if student:

                    # =================================
                    # GET ENROLLMENTS AND RESULTS
                    # =================================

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

                    # =================================
                    # SUMMARY CALCULATION
                    # =================================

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

                    score_display = (
                        f"{average_score:.1f}"
                        if average_score is not None
                        else "N/A"
                    )

                    # =================================
                    # ACADEMIC OVERVIEW
                    # =================================

                    st.html("""
                    <div class="student-section">
                        📊 Academic Overview
                    </div>
                    """)

                    col1, col2 = st.columns(2)

                    with col1:

                        st.html(f"""
                        <div class="student-stat stat-pink">
                            <div class="stat-label">
                                🎓 Total Enrollments
                            </div>
                            <div class="stat-value">
                                {total_enrollments}
                            </div>
                        </div>
                        """)

                    with col2:

                        st.html(f"""
                        <div class="student-stat stat-blue">
                            <div class="stat-label">
                                📈 Average Score
                            </div>
                            <div class="stat-value">
                                {score_display}
                            </div>
                        </div>
                        """)

                    st.divider()

                    # =================================
                    # MY PROFILE
                    # =================================

                    st.html("""
                    <div class="student-section">
                        👤 My Profile
                    </div>
                    """)

                    student_id_display = html.escape(
                        str(student["id_student"])
                    )

                    gender_display = html.escape(
                        str(student["gender"] or "-")
                    )

                    education_display = html.escape(
                        str(student["highest_education"] or "-")
                    )

                    age_display = html.escape(
                        str(student["age_band"] or "-")
                    )

                    st.html(f"""
                    <div class="profile-card">
                        <div class="profile-layout">

                            <div class="profile-avatar">
                                🎓
                            </div>

                            <div class="profile-column">

                                <div class="profile-item">
                                    <div class="profile-label">
                                        🪪 Student ID
                                    </div>
                                    <div class="profile-value">
                                        <span class="profile-pill">
                                            {student_id_display}
                                        </span>
                                    </div>
                                </div>

                                <div class="profile-item">
                                    <div class="profile-label">
                                        ⚧ Gender
                                    </div>
                                    <div class="profile-value">
                                        {gender_display}
                                    </div>
                                </div>

                            </div>

                            <div class="profile-column">

                                <div class="profile-item">
                                    <div class="profile-label">
                                        🎓 Highest Education
                                    </div>
                                    <div class="profile-value">
                                        {education_display}
                                    </div>
                                </div>

                                <div class="profile-item">
                                    <div class="profile-label">
                                        👥 Age Band
                                    </div>
                                    <div class="profile-value">
                                        {age_display}
                                    </div>
                                </div>

                            </div>

                        </div>
                    </div>
                    """)

                    st.divider()

                    # =================================
                    # ENROLLMENTS AND RESULTS
                    # =================================

                    st.html("""
                    <div class="student-section">
                        📚 My Enrollments and Results
                    </div>
                    """)

                    if results:

                        table_rows = ""

                        for row in results:

                            module = html.escape(
                                str(row["code_module"] or "-")
                            )

                            presentation = html.escape(
                                str(row["code_presentation"] or "-")
                            )

                            lecturer = html.escape(
                                str(row["lecturer_name"] or "-")
                            )

                            final_result = html.escape(
                                str(row["final_result"] or "-")
                            )

                            avg_score = (
                                html.escape(str(row["avg_score"]))
                                if row["avg_score"] is not None
                                else "-"
                            )

                            exam_score = (
                                html.escape(str(row["avg_score_exam"]))
                                if row["avg_score_exam"] is not None
                                else "-"
                            )

                            if final_result.lower() == "pass":

                                result_display = (
                                    '<span class="pass-badge">✓ Pass</span>'
                                )

                            else:

                                result_display = (
                                    f'<span class="other-badge">'
                                    f'{final_result}</span>'
                                )

                            table_rows += f"""
                            <tr>
                                <td>{module}</td>
                                <td>{presentation}</td>
                                <td>{lecturer}</td>
                                <td>{result_display}</td>
                                <td>{avg_score}</td>
                                <td>{exam_score}</td>
                            </tr>
                            """

                        table_html = f"""
                        <div class="record-wrapper">
                            <table class="record-table">

                                <thead>
                                    <tr>
                                        <th>📖 Code Module</th>
                                        <th>🎓 Code Presentation</th>
                                        <th>👤 Lecturer Name</th>
                                        <th>📄 Final Result</th>
                                        <th>📊 Avg. Score</th>
                                        <th>📝 Avg. Score Exam</th>
                                    </tr>
                                </thead>

                                <tbody>
                                    {table_rows}
                                </tbody>

                            </table>
                        </div>
                        """

                        st.html(table_html)

                    else:

                        st.info(
                            "You do not have any enrollment records yet."
                        )

                else:

                    st.warning("Student record not found.")

            except mysql.connector.Error as err:

                st.error(f"Database error: {err}")

            finally:

                if cursor is not None:
                    cursor.close()

                if conn is not None:
                    conn.close()
