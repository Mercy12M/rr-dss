import streamlit as st
from engine import assess_release, DECISION_RULES
from demo_data import load_demo_data
from database import (
    init_db,
    save_assessment,
    get_assessments,
    get_dashboard_stats
)
import pandas as pd
import plotly.express as px
import json

from streamlit_option_menu import option_menu

st.set_page_config(
    page_title="RR-DSS",
    page_icon="🛡️",
    layout="wide"
)

init_db()
st.markdown("""
    <style>
        .stApp {
            background: linear-gradient(135deg, #F8FAFC 0%, #EEF6FF 100%);
            color: #0F172A;
        }

        section[data-testid="stSidebar"] {
            background: linear-gradient(180deg, #E0F2FE 0%, #ECFDF5 100%);
            border-right: 1px solid #CBD5E1;
        }

        section[data-testid="stSidebar"] * {
            color: #0F172A !important;
        }

        h1, h2, h3, h4, h5, h6 {
            color: #0F172A !important;
            font-weight: 700 !important;
        }

        p, label, div, span {
            color: #1E293B;
        }

        .stTextInput input,
        .stNumberInput input,
        .stSelectbox div[data-baseweb="select"] > div,
        .stTextArea textarea {
            background-color: #FFFFFF !important;
            color: #0F172A !important;
            border: 1px solid #CBD5E1 !important;
            border-radius: 10px !important;
        }

        .stButton > button,
        .stDownloadButton > button {
            background: linear-gradient(90deg, #14B8A6 0%, #38BDF8 100%);
            color: white !important;
            border: none !important;
            border-radius: 10px !important;
            padding: 0.6rem 1.2rem !important;
            font-weight: 600 !important;
        }

        .stButton > button:hover,
        .stDownloadButton > button:hover {
            background: linear-gradient(90deg, #0F766E 0%, #0284C7 100%);
            color: white !important;
        }

        div[data-testid="stMetric"] {
            background: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 16px;
            padding: 1rem;
            box-shadow: 0 4px 12px rgba(15, 23, 42, 0.06);
        }

        div[data-testid="stMetricLabel"] {
            color: #475569 !important;
            font-weight: 600;
        }

        div[data-testid="stMetricValue"] {
            color: #0F172A !important;
            font-weight: 700;
        }

        .stAlert {
            border-radius: 12px !important;
        }

        .block-container {
            padding-top: 2rem;
            padding-bottom: 2rem;
        }

        hr {
            border: none;
            height: 1px;
            background: #CBD5E1;
        }

        .stDataFrame, .stTable {
            background: #FFFFFF;
            border-radius: 12px;
        }
    </style>
""", unsafe_allow_html=True)

st.title("🛡️ RR-DSS")

st.subheader(
    "Release Readiness Decision Support System"
)

st.caption(
    "Designed for the Nigerian Banking Sector"
)

st.divider()

with st.sidebar:

    st.markdown("## 🛡️ RR-DSS")

    st.caption("RELEASE MANAGEMENT")

    st.divider()

    page = option_menu(
        menu_title=None,

        options=[
            "Dashboard",
            "New Assessment",
            "Assessment History",
            "Decision Rules",
            "About"
        ],

        icons=[
            "speedometer2",
            "clipboard-plus",
            "clock-history",
            "list-check",
            "info-circle"
        ],

        default_index=0,

        styles={
            "container": {
                "padding": "0px",
                "background-color": "transparent"
            },

            "icon": {
                "font-size": "19px"
            },

            "nav-link": {
                "font-size": "15px",
                "font-weight": "500",
                "text-align": "left",
                "margin": "8px 0px",
                "padding": "14px 12px",
                "border": "1px solid #CBD5E1",
                "border-radius": "10px",
                "background-color": "#FFFFFF",
                "color": "#0F172A",
                "--hover-color": "#CFFAFE"
            },

            "nav-link-selected": {
                "background": "linear-gradient(90deg, #0F766E, #0891B2)",
                "color": "#FFFFFF",
                "font-weight": "600",
                "border": "1px solid #0891B2",
                "box-shadow": "0 4px 10px rgba(8,145,178,0.20)"
            }
        }
    )

    st.divider()

    st.caption("RR-DSS | Version 1.0")
    st.caption("Software Quality & Release Governance")


if page == "Dashboard":

    st.header("Release Readiness Dashboard")

    st.write(
        "Monitor software release readiness "
        "and support informed deployment decisions."
    )

    col1, col2, col3, col4 = st.columns(4)

    with st.expander("🧪 Demonstration Workspace"):

        st.write(
            "Explore RR-DSS using preconfigured "
            "simulated banking software release scenarios."
        )

        st.caption(
            "These records are synthetic and intended "
            "for academic demonstration only."
        )

        if st.button(
            "Load Demo Data",
            type="primary",
            key="load_demo_data"
        ):

            try:

                added = load_demo_data()

                if added > 0:

                    st.success(
                        f"{added} simulated assessments "
                        "loaded successfully."
                    )

                else:

                    st.info(
                        "Demo data already exists. "
                        "No duplicate records were added."
                    )

            except Exception as error:

                st.error(
                    f"Unable to load demo data: {error}"
                )

    stats = get_dashboard_stats()

    col1.metric("Total Assessments", stats["total"])
    col2.metric("GO", stats["go"])
    col3.metric("Conditional GO", stats["conditional"])
    col4.metric("NO-GO", stats["no_go"])

    if stats["total"] == 0:
        st.info("No release assessments recorded yet.")

    else:
        st.subheader("Release Recommendation Distribution")

        chart_data = {
            "Recommendation": [
                "GO",
                "CONDITIONAL GO",
                "NO-GO"
            ],
            "Count": [
                stats["go"],
                stats["conditional"],
                stats["no_go"]
            ]
        }

        fig = px.bar(
            chart_data,
            x="Recommendation",
            y="Count",
            color="Recommendation",
            color_discrete_map={
                "GO": "#14B8A6",
                "CONDITIONAL GO": "#F59E0B",
                "NO-GO": "#EF4444"
            },
            text="Count"
        )

        fig.update_layout(
            showlegend=False,
            xaxis_title="Release Recommendation",
            yaxis_title="Number of Assessments",
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
            font=dict(color="#0F172A"),
            margin=dict(l=20, r=20, t=40, b=20)
        )
        

        st.plotly_chart(fig, use_container_width=True)


elif page == "New Assessment":

    st.header("New Release Assessment")

    st.write(
        "Complete the assessment form to determine "
        "whether a software release is ready for deployment."
    )

    with st.form("release_assessment"):

        st.subheader("1. Release Information")

        col1, col2 = st.columns(2)

        application = col1.text_input(
            "Application Name"
        )

        version = col2.text_input(
            "Release Version"
        )

        assessor = st.text_input(
            "Assessed By"
        )

        st.divider()

        st.subheader("2. Software Testing Metrics")

        col1, col2, col3 = st.columns(3)

        planned = col1.number_input(
            "Planned Test Cases",
            min_value=0,
            value=100,
            step=1
        )

        executed = col2.number_input(
            "Executed Test Cases",
            min_value=0,
            value=100,
            step=1
        )

        passed = col3.number_input(
            "Passed Test Cases",
            min_value=0,
            value=98,
            step=1
        )

        st.divider()

        st.subheader("3. Outstanding Defects")

        col1, col2 = st.columns(2)

        critical = col1.number_input(
            "Open Critical Defects",
            min_value=0,
            value=0,
            step=1
        )

        high = col2.number_input(
            "Open High-Severity Defects",
            min_value=0,
            value=0,
            step=1
        )

        st.divider()

        st.subheader("4. Release Readiness Controls")

        st.caption(
            "Select the current status of each control."
        )

        options = ["Not assessed", "Yes", "No"]

        critical_requirements = st.selectbox(
            "Critical business requirements satisfied?",
            options
        )

        uat = st.selectbox(
            "UAT approval obtained?",
            options
        )

        security = st.selectbox(
            "Security clearance obtained?",
            options
        )

        regulatory = st.selectbox(
            "Mandatory regulatory controls satisfied?",
            options
        )

        rollback = st.selectbox(
            "Rollback plan validated?",
            options
        )

        business = st.selectbox(
            "Business approval obtained?",
            options
        )

        submitted = st.form_submit_button(
            "Assess Release Readiness",
            type="primary"
        )

    if submitted:

        if not all([
            application.strip(),
            version.strip(),
            assessor.strip()
        ]):

            st.error(
                "Please complete all release information fields."
            )

        else:

            def convert_status(value):
                if value == "Yes":
                    return True
                elif value == "No":
                    return False
                return None

            data = {
                "planned_tests": planned,
                "executed_tests": executed,
                "passed_tests": passed,
                "critical_defects": critical,
                "high_defects": high,
                "critical_requirements":
                    convert_status(critical_requirements),
                "uat_approval":
                    convert_status(uat),
                "security_clearance":
                    convert_status(security),
                "regulatory_compliance":
                    convert_status(regulatory),
                "rollback_ready":
                    convert_status(rollback),
                "business_approval":
                    convert_status(business)
            }

            result = assess_release(data)

            assessment_id = save_assessment(
                application,
                version,
                assessor,
                data,
                result
            )

            st.success(
                f"Assessment #{assessment_id} saved successfully."
            )

            st.divider()

            st.header("Release Assessment Result")

            st.write(f"Application: {application}")
            st.write(f"Release Version: {version}")
            st.write(f"Assessed By: {assessor}")

            recommendation = result["recommendation"]

            if recommendation == "GO":

                st.success(
                    "GO — All configured readiness "
                    "conditions have been satisfied."
                )

            elif recommendation == "CONDITIONAL GO":

                st.warning(
                    "CONDITIONAL GO — Outstanding "
                    "conditions require resolution or "
                    "authorised risk acceptance."
                )

            else:

                st.error(
                    "NO-GO — Mandatory release "
                    "conditions have not been satisfied."
                )

            col1, col2, col3, col4 = st.columns(4)

            coverage = result["coverage"]
            pass_rate = result["pass_rate"]

            col1.metric(
                "Test Coverage",
                f"{coverage}%"
                if coverage is not None else "N/A"
            )

            col2.metric(
                "Test Pass Rate",
                f"{pass_rate}%"
                if pass_rate is not None else "N/A"
            )

            col3.metric(
                "Mandatory Blockers",
                len(result["blockers"])
            )

            col4.metric(
                "Conditional Risks",
                len(result["warnings"])
            )

            if result["validation_errors"]:

                st.subheader("Input Validation Issues")

                for error in result["validation_errors"]:
                    st.error(error)

            if result["blockers"]:

                st.subheader("Mandatory Release Blockers")

                for blocker in result["blockers"]:
                    st.error(blocker)

            if result["warnings"]:

                st.subheader("Conditional Release Risks")

                for warning in result["warnings"]:
                    st.warning(warning)

            st.subheader("Triggered Decision Rules")

            for rule in result["triggered_rules"]:

                st.write(
                    f"{rule}: {DECISION_RULES[rule]}"
                )

            st.caption(
                "This recommendation supports management "
                "decisions and does not constitute "
                "final deployment authorisation."
            )


elif page == "Assessment History":

    st.header("Assessment History")

    st.write(
        "View and retrieve previously completed "
        "software release assessments."
    )

    assessments = get_assessments()

    if not assessments:

        st.info("No assessment records available.")

    else:

        df = pd.DataFrame(assessments)

        st.metric("Total Assessment Records", len(df))

        selected_status = st.selectbox(
            "Filter by Recommendation",
            [
                "All",
                "GO",
                "CONDITIONAL GO",
                "NO-GO"
            ]
        )

        if selected_status != "All":

            filtered_df = df[
                df["recommendation"] == selected_status
            ]

        else:

            filtered_df = df

        display_columns = [
            "id",
            "application",
            "version",
            "assessor",
            "assessment_date",
            "coverage",
            "pass_rate",
            "recommendation"
        ]

        display_df = filtered_df[
            display_columns
        ].rename(columns={
            "id": "Assessment ID",
            "application": "Application",
            "version": "Release Version",
            "assessor": "Assessed By",
            "assessment_date": "Assessment Date",
            "coverage": "Coverage (%)",
            "pass_rate": "Pass Rate (%)",
            "recommendation": "Recommendation"
        })

        st.dataframe(
            display_df,
            use_container_width=True,
            hide_index=True
        )

        st.divider()

        st.subheader("View Assessment Details")

        if filtered_df.empty:

            st.info(
                "No assessments match the selected filter."
            )

        else:

            selected_id = st.selectbox(
                "Select Assessment ID",
                filtered_df["id"].tolist()
            )

            record = filtered_df[
                filtered_df["id"] == selected_id
            ].iloc[0]

            st.write(
                f"Application: {record['application']}"
            )

            st.write(
                f"Release Version: {record['version']}"
            )

            st.write(
                f"Assessed By: {record['assessor']}"
            )

            recommendation = record["recommendation"]

            if recommendation == "GO":

                st.success(recommendation)

            elif recommendation == "CONDITIONAL GO":

                st.warning(recommendation)

            else:

                st.error(recommendation)

            blockers = json.loads(record["blockers"])
            warnings = json.loads(record["warnings"])
            rules = json.loads(record["triggered_rules"])
            errors = json.loads(record["validation_errors"])

            st.subheader("Mandatory Release Blockers")

            if blockers:
                for blocker in blockers:
                    st.error(blocker)
            else:
                st.write("No mandatory blockers identified.")

            st.subheader("Conditional Risks")

            if warnings:
                for warning in warnings:
                    st.warning(warning)
            else:
                st.write("No conditional risks identified.")

            if errors:
                st.subheader("Input Validation Issues")
                for error in errors:
                    st.error(error)

            st.subheader("Triggered Decision Rules")

            for rule in rules:
                st.write(
                    f"{rule}: {DECISION_RULES[rule]}"
                )

        st.divider()

        st.download_button(
            label="Download Assessment History (CSV)",
            data=display_df.to_csv(index=False),
            file_name="rr_dss_assessment_history.csv",
            mime="text/csv"
        )


elif page == "Decision Rules":

    st.header("Release Readiness Decision Rules")

    st.write(
        "The system evaluates software release readiness "
        "using thirteen predefined decision rules."
    )

    rules_data = []

    for rule_id, description in DECISION_RULES.items():

        number = int(rule_id[1:])

        if number <= 9:
            category = "Mandatory Blocker"
            outcome = "NO-GO"

        elif number <= 12:
            category = "Conditional Risk"
            outcome = "CONDITIONAL GO"

        else:
            category = "Ready for Release"
            outcome = "GO"

        rules_data.append({
            "Rule ID": rule_id,
            "Decision Condition": description,
            "Category": category,
            "Recommendation": outcome
        })

    st.dataframe(
        pd.DataFrame(rules_data),
        use_container_width=True,
        hide_index=True
    )

    st.subheader("Decision Priority")

    st.error(
        "NO-GO: Mandatory blockers take precedence."
    )

    st.warning(
        "CONDITIONAL GO: Outstanding conditions "
        "require resolution or authorised acceptance."
    )

    st.success(
        "GO: All configured readiness "
        "criteria have been satisfied."
    )

    st.info(
        "Decision thresholds are configurable design "
        "parameters in the source code, not universal "
        "banking regulatory requirements."
    )


elif page == "About":
    st.header("About RR-DSS")

    st.write(
        "A rule-based decision support system "
        "for software release readiness assessment "
        "in the Nigerian banking sector."
    )

    st.write("Master of Information Technology")
    st.write("Miva Open University")
    st.write("MIT 8212 — Seminar")

st.divider()
st.caption("RR-DSS | Version 1.0")
