import streamlit as st
import pandas as pd
import random
import io

from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet

import plotly.express as px

st.set_page_config(
    page_title="Smart Group Generator",
    page_icon="🎓",
    layout="wide"
)

st.title("🎓 Smart Student Group Generator")

# -----------------------------
# DATA INPUT
# -----------------------------

source = st.radio(
    "Input Method",
    ["Upload File", "Paste Text"]
)

df = None

if source == "Upload File":

    file = st.file_uploader(
        "Upload CSV / XLSX",
        type=["csv", "xlsx"]
    )

    if file:

        if file.name.endswith(".csv"):
            df = pd.read_csv(file)

        else:
            df = pd.read_excel(file)

else:

    txt = st.text_area(
        "Paste Data",
        height=200,
        placeholder="""
Rahul,Male
Priya,Female
Aman,Male
Neha,Female
"""
    )

    if txt:

        rows = []

        for line in txt.split("\n"):

            if "," in line:

                name, gender = line.split(",", 1)

                rows.append({
                    "Name": name.strip(),
                    "Gender": gender.strip()
                })

        df = pd.DataFrame(rows)

# -----------------------------
# MAIN
# -----------------------------

if df is not None and not df.empty:

    required = {"Name", "Gender"}

    if not required.issubset(df.columns):

        st.error(
            "Columns required: Name, Gender"
        )

        st.stop()

    df["Gender"] = (
        df["Gender"]
        .astype(str)
        .str.strip()
        .str.title()
    )

    st.subheader("Original Data")
    st.dataframe(df)

    girls = df[
        df["Gender"] == "Female"
    ]["Name"].tolist()

    boys = df[
        df["Gender"] == "Male"
    ]["Name"].tolist()

    # -----------------------------
    # SHOW GIRLS BOYS TABLE
    # -----------------------------

    max_len = max(
        len(girls),
        len(boys)
    )

    girls_show = girls + \
        ["Unknown"] * (max_len - len(girls))

    boys_show = boys + \
        ["Unknown"] * (max_len - len(boys))

    gender_df = pd.DataFrame({
        "Girls": girls_show,
        "Boys": boys_show
    })

    st.subheader("Girls & Boys")

    st.dataframe(gender_df)

    # -----------------------------
    # SETTINGS
    # -----------------------------

    group_size = st.number_input(
        "Group Size",
        min_value=2,
        value=4
    )

    project_input = st.text_area(
        "Projects (one per line)",
        height=150
    )

    if "result_df" not in st.session_state:
        st.session_state.result_df = None
        st.session_state.groups = None
        st.session_state.gender_df = None

    generate = st.button(
        "🚀 Generate Groups"
    )

    if generate:

        girls_students = [
            {"Name": n, "Gender": "Female"}
            for n in girls
        ]

        boys_students = [
            {"Name": n, "Gender": "Male"}
            for n in boys
        ]

        random.shuffle(girls_students)
        random.shuffle(boys_students)

        groups = []

        # --------------------------------
        # SMART GROUP GENERATION
        # --------------------------------

        while girls_students and boys_students:

            group = []

            group.append(
                girls_students.pop()
            )

            group.append(
                boys_students.pop()
            )

            while len(group) < group_size:

                remaining = (
                    girls_students +
                    boys_students
                )

                if not remaining:
                    break

                member = random.choice(
                    remaining
                )

                group.append(member)

                if member["Gender"] == "Female":
                    girls_students.remove(member)

                else:
                    boys_students.remove(member)

            groups.append(group)

        remaining = (
            girls_students +
            boys_students
        )

        while remaining:

            groups.append(
                remaining[:group_size]
            )

            remaining = remaining[group_size:]

        # merge tiny last group
        if len(groups) > 1:

            if len(groups[-1]) < 2:

                groups[-2].extend(
                    groups[-1]
                )

                groups.pop()

        # -----------------------------
        # PROJECT ASSIGNMENT
        # -----------------------------

        projects = [
            p.strip()
            for p in project_input.split("\n")
            if p.strip()
        ]

        random.shuffle(projects)
        projects = projects[: len(groups)]

        result = []

        for i, group in enumerate(groups):
            if projects:
                project = projects[i] if i < len(projects) else "Not Assigned"
            else:
                project = "Not Assigned"

            result.append({
                "Group": f"G{i+1}",
                "Project": project,
                "Members": ", ".join([x["Name"] for x in group])
            })

        result_df = pd.DataFrame(result)
        st.session_state.groups = groups
        st.session_state.result_df = result_df
        st.session_state.gender_df = gender_df

    elif st.session_state.result_df is not None:
        groups = st.session_state.groups
        result_df = st.session_state.result_df
        gender_df = st.session_state.gender_df

    if st.session_state.result_df is not None:
        # -----------------------------
        # SHOW GROUPS
        # -----------------------------

        st.subheader("Generated Groups")

        for idx, grp in enumerate(groups):

            st.markdown(
                f"### G{idx+1}"
            )

            group_df = pd.DataFrame(grp)

            st.dataframe(
                group_df,
                use_container_width=True
            )

        st.subheader(
            "Project Assignment"
        )

        st.dataframe(result_df)

        # -----------------------------
        # STATISTICS
        # -----------------------------

        st.subheader(
            "Statistics"
        )

        c1, c2, c3, c4 = st.columns(4)

        c1.metric(
            "Students",
            len(df)
        )

        c2.metric(
            "Girls",
            len(girls)
        )

        c3.metric(
            "Boys",
            len(boys)
        )

        c4.metric(
            "Groups",
            len(groups)
        )

        chart_df = pd.DataFrame({
            "Gender":
            ["Girls", "Boys"],
            "Count":
            [len(girls), len(boys)]
        })

        pie = px.pie(
            chart_df,
            names="Gender",
            values="Count",
            title="Gender Distribution"
        )

        st.plotly_chart(
            pie,
            use_container_width=True
        )

        # -----------------------------
        # SEARCH STUDENT
        # -----------------------------

        st.subheader(
            "Search Student"
        )

        search = st.text_input(
            "Student Name"
        )

        if search:

            found = False

            for _, row in result_df.iterrows():

                if search.lower() in \
                   row["Members"].lower():

                    st.success(
                        f"{search} → "
                        f"{row['Group']} | "
                        f"{row['Project']}"
                    )

                    found = True

            if not found:

                st.warning(
                    "Student not found"
                )

        # -----------------------------
        # EXCEL EXPORT
        # -----------------------------

        excel_buffer = io.BytesIO()

        with pd.ExcelWriter(
            excel_buffer,
            engine="openpyxl"
        ) as writer:

            result_df.to_excel(
                writer,
                sheet_name="Groups",
                index=False
            )

            gender_df.to_excel(
                writer,
                sheet_name="Gender",
                index=False
            )

        st.download_button(
            "📥 Download Excel",
            excel_buffer.getvalue(),
            file_name="groups.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )

        # -----------------------------
        # PDF EXPORT
        # -----------------------------

        pdf_buffer = io.BytesIO()

        doc = SimpleDocTemplate(
            pdf_buffer
        )

        styles = getSampleStyleSheet()

        story = []

        story.append(
            Paragraph(
                "Student Group Report",
                styles["Title"]
            )
        )

        story.append(
            Spacer(1, 12)
        )

        for _, row in result_df.iterrows():

            story.append(
                Paragraph(
                    f"<b>{row['Group']}</b>",
                    styles["Heading2"]
                )
            )

            story.append(
                Paragraph(
                    f"Project: {row['Project']}",
                    styles["BodyText"]
                )
            )

            story.append(
                Paragraph(
                    row["Members"],
                    styles["BodyText"]
                )
            )

            story.append(
                Spacer(1, 10)
            )

        doc.build(story)

        st.download_button(
            "📄 Download PDF",
            pdf_buffer.getvalue(),
            file_name="group_report.pdf",
            mime="application/pdf"
        )