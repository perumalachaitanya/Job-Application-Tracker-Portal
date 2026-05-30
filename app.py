import streamlit as st
import sqlite3
import pandas as pd
import os

# ==========================
# DATABASE
# ==========================

conn = sqlite3.connect(
    "job_tracker.db",
    check_same_thread=False
)

cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS applications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    company_name TEXT NOT NULL,
    role TEXT NOT NULL,
    status TEXT NOT NULL,
    application_date TEXT,
    interview_date TEXT,
    notes TEXT,
    resume_file TEXT,
    cover_letter_file TEXT
)
""")

conn.commit()

# ==========================
# PAGE CONFIG
# ==========================

st.set_page_config(
    page_title="Job Application Tracker",
    page_icon="💼",
    layout="wide"
)

# ==========================
# SIDEBAR
# ==========================

st.sidebar.title("📌 Navigation")

page = st.sidebar.radio(
    "Go To",
    [
        "Dashboard",
        "Add Application",
        "View Applications",
        "Analytics"
    ]
)

st.title("💼 Job Application Tracker Portal")

st.markdown("---")

# ==========================
# DASHBOARD
# ==========================

if page == "Dashboard":

    cursor.execute(
        "SELECT COUNT(*) FROM applications"
    )
    total = cursor.fetchone()[0]

    cursor.execute(
        "SELECT COUNT(*) FROM applications WHERE status='Interview'"
    )
    interviews = cursor.fetchone()[0]

    cursor.execute(
        "SELECT COUNT(*) FROM applications WHERE status='Offer'"
    )
    offers = cursor.fetchone()[0]

    cursor.execute(
        "SELECT COUNT(*) FROM applications WHERE status='Rejected'"
    )
    rejected = cursor.fetchone()[0]

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Total Applications",
        total
    )

    c2.metric(
        "Interviews",
        interviews
    )

    c3.metric(
        "Offers",
        offers
    )

    c4.metric(
        "Rejected",
        rejected
    )

# ==========================
# ADD APPLICATION
# ==========================

elif page == "Add Application":

    st.subheader("➕ Add Application")

    company = st.text_input(
        "Company Name"
    )

    role = st.text_input(
        "Role"
    )

    status = st.selectbox(
        "Status",
        [
            "Applied",
            "Interview",
            "Offer",
            "Rejected"
        ]
    )

    application_date = st.date_input(
        "Application Date"
    )

    notes = st.text_area(
        "Notes"
    )

    resume = st.file_uploader(
        "Upload Resume",
        type=["pdf", "docx"]
    )

    cover_letter = st.file_uploader(
        "Upload Cover Letter",
        type=["pdf", "docx"]
    )

    if st.button(
        "Save Application"
    ):

        resume_name = ""

        cover_name = ""

        if resume:

            resume_name = resume.name

            with open(
                os.path.join(
                    "uploads",
                    resume.name
                ),
                "wb"
            ) as f:

                f.write(
                    resume.getbuffer()
                )

        if cover_letter:

            cover_name = cover_letter.name

            with open(
                os.path.join(
                    "uploads",
                    cover_letter.name
                ),
                "wb"
            ) as f:

                f.write(
                    cover_letter.getbuffer()
                )

        cursor.execute("""
        INSERT INTO applications
        (
            company_name,
            role,
            status,
            application_date,
            interview_date,
            notes,
            resume_file,
            cover_letter_file
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            company,
            role,
            status,
            str(application_date),
            "",
            notes,
            resume_name,
            cover_name
        ))

        conn.commit()

        st.success(
            "Application Saved!"
        )

# ==========================
# VIEW APPLICATIONS
# ==========================

elif page == "View Applications":

    st.subheader(
        "📋 Applications"
    )

    search = st.text_input(
        "🔍 Search"
    )

    filter_status = st.selectbox(
        "Filter Status",
        [
            "All",
            "Applied",
            "Interview",
            "Offer",
            "Rejected"
        ]
    )

    cursor.execute(
        "SELECT * FROM applications ORDER BY id DESC"
    )

    applications = cursor.fetchall()

    filtered = []

    for app in applications:

        matches_search = (
            search.lower() in app[1].lower()
            or search.lower() in app[2].lower()
        ) if search else True

        matches_status = (
            filter_status == "All"
            or app[3] == filter_status
        )

        if matches_search and matches_status:

            filtered.append(app)

    if filtered:

        data = []

        for app in filtered:

            data.append({
                "ID": app[0],
                "Company": app[1],
                "Role": app[2],
                "Status": app[3]
            })

        st.dataframe(
            pd.DataFrame(data),
            use_container_width=True
        )

        st.markdown("---")

        for app in filtered:

            st.write(
                f"### 🏢 {app[1]}"
            )

            st.write(
                f"Role: {app[2]}"
            )

            st.write(
                f"Status: {app[3]}"
            )

            st.write(
                f"Resume: {app[7]}"
            )

            st.write(
                f"Cover Letter: {app[8]}"
            )

            if st.button(
                f"Delete {app[0]}",
                key=f"d{app[0]}"
            ):

                cursor.execute(
                    """
                    DELETE FROM applications
                    WHERE id=?
                    """,
                    (app[0],)
                )

                conn.commit()

                st.rerun()

            st.markdown("---")

# ==========================
# ANALYTICS
# ==========================

elif page == "Analytics":

    st.subheader(
        "📈 Analytics"
    )

    cursor.execute("""
    SELECT status,
    COUNT(*)
    FROM applications
    GROUP BY status
    """)

    data = cursor.fetchall()

    if data:

        df = pd.DataFrame(
            data,
            columns=[
                "Status",
                "Count"
            ]
        )

        st.dataframe(
            df,
            use_container_width=True
        )

        st.bar_chart(
            df.set_index(
                "Status"
            )
        )