import streamlit as st
import pandas as pd
import plotly.express as px
from google import genai

# ---------- PAGE CONFIG ----------
st.set_page_config(
    page_title="RecoverAI",
    page_icon="🏥",
    layout="wide"
)

# ---------- GEMINI CLIENT ----------
client = genai.Client(
    api_key=st.secrets["GEMINI_API_KEY"]
)

# ---------- RECOVERAI UI STYLING ----------

st.markdown("""
<style>

/* Main background */
.stApp {
    background: linear-gradient(135deg, #eef5fb 0%, #f8fbff 100%);
}

/* Main content spacing */
.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
    max-width: 1200px;
}

/* Main headings */
h1 {
    color: #12304a !important;
    font-weight: 800 !important;
}

h2, h3 {
    color: #164e63 !important;
    font-weight: 700 !important;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #12304a, #164e63);
}

[data-testid="stSidebar"] * {
    color: white !important;
}

/* Metric cards */
[data-testid="stMetric"] {
    background: white;
    padding: 22px 20px;
    border-radius: 16px;
    border: 1px solid #dce8f2;
    box-shadow: 0 4px 12px rgba(18, 48, 74, 0.07);
}

/* Metric labels */
[data-testid="stMetricLabel"] {
    color: #60758a !important;
    font-weight: 600 !important;
}

/* Metric values */
[data-testid="stMetricValue"] {
    color: #12304a !important;
    font-size: 30px !important;
    font-weight: 800 !important;
}

/* Buttons */
.stButton > button {
    background-color: #167d9a;
    color: white;
    border: none;
    border-radius: 10px;
    padding: 0.65rem 1.2rem;
    font-weight: 700;
    transition: 0.2s;
}

.stButton > button:hover {
    background-color: #105d76;
    color: white;
    border: none;
}

/* Input boxes */
.stTextInput input,
.stTextArea textarea,
.stSelectbox div[data-baseweb="select"],
.stNumberInput input {
    border-radius: 10px !important;
}

/* Progress bars */
div[data-testid="stProgressBar"] {
    background-color: #dce8f2;
    border-radius: 10px;
}

div[data-testid="stProgressBar"] > div > div {
    background-color: #168aad;
    border-radius: 10px;
}

/* Alert boxes */
div[data-testid="stAlert"] {
    border-radius: 12px;
}

/* Checkbox spacing */
.stCheckbox {
    padding: 4px 0;
}

/* Dividers */
hr {
    border-color: #dce8f2;
}

/* Dataframes */
[data-testid="stDataFrame"] {
    border-radius: 12px;
}

/* Download button */
.stDownloadButton > button {
    background-color: #164e63;
    color: white;
    border-radius: 10px;
    font-weight: 700;
}

</style>
""", unsafe_allow_html=True)

# ---------- SESSION DATA ----------
if "tasks" not in st.session_state:
    st.session_state.tasks = [
        "Review discharge instructions",
        "Follow prescribed medication plan",
        "Complete daily recovery check-in",
        "Confirm follow-up appointment",
        "Complete approved recovery activity"
    ]

if "checkin" not in st.session_state:
    st.session_state.checkin = {}

if "discharge_text" not in st.session_state:
    st.session_state.discharge_text = ""

# Use AI-generated tasks if available
if "ai_tasks" in st.session_state:
    st.session_state.tasks = st.session_state.ai_tasks

# ---------- SIDEBAR ----------
st.sidebar.title("🏥 RecoverAI")
st.sidebar.caption("Your Hospital-to-Home Guardian")

page = st.sidebar.radio(
    "Navigate",
    [
        "Dashboard",
        "Discharge Plan",
        "Daily Check-in",
        "Recovery Gaps",
        "Caregiver View",
        "Analytics"
    ]
)

if st.sidebar.button("Reset Checklist"):
    for i in range(len(st.session_state.tasks)):
        st.session_state[f"task_checkbox_{i}"] = False
    st.rerun()

st.sidebar.divider()
st.sidebar.caption("DEMO MODE • Sample data only")

# ---------- CALCULATIONS ----------
total = len(st.session_state.tasks)

# Initialize checkbox states
for i in range(total):
    st.session_state.setdefault(
        f"task_checkbox_{i}",
        False
    )

# Calculate completed tasks
completed = sum(
    st.session_state.get(f"task_checkbox_{i}", False)
    for i in range(total)
)

progress = int((completed / total) * 100) if total else 0

# Calculate Care Gaps dynamically
checkin = st.session_state.get("checkin", {})

care_gaps = 0

if checkin:

    if checkin.get("Medicine") in ["No", "Partially"]:
        care_gaps += 1

    if checkin.get("Support") == "No":
        care_gaps += 1

    if checkin.get("Appointment") in ["No", "Not sure"]:
        care_gaps += 1

    if checkin.get("Instructions") in ["No", "Partially"]:
        care_gaps += 1

# ---------- DASHBOARD ----------
if page == "Dashboard":

    # ---------- WELCOME BANNER ----------

    st.markdown("""
    <div style="
        background: linear-gradient(120deg, #12304a, #168aad);
        padding: 30px;
        border-radius: 18px;
        margin-bottom: 20px;
    ">
        <h1 style="color: white; margin-bottom: 8px;">
            Good evening 👋
        </h1>
        <p style="color: #e8f6ff; font-size: 18px;">
            Welcome to RecoverAI — your personal hospital-to-home
            recovery companion.
        </p>
        <p style="color: #d5efff;">
            Track your recovery, understand your care plan,
            and stay connected with your support system.
        </p>
    </div>
    """, unsafe_allow_html=True)


    # ---------- SUMMARY CARDS ----------

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("📋 Tasks Completed", f"{completed}/{total}")
    c2.metric("📈 Recovery Progress", f"{progress}%")
    c3.metric("🚦 Care Gaps", care_gaps)
    c4.metric("📅 Follow-up", "Needs confirmation")


    # ---------- RECOVERY CHECKLIST ----------

    st.subheader("📋 Today's Recovery Checklist")

    st.markdown("""
    <div style="
        background-color: white;
        padding: 18px;
        border-radius: 16px;
        border: 1px solid #dce8f2;
        margin-bottom: 12px;
    ">
        <p style="color: #60758a;">
            Complete your recovery tasks at your own pace.
        </p>
    </div>
    """, unsafe_allow_html=True)

    for i, task in enumerate(st.session_state.tasks):
      st.checkbox(
        task,
        key=f"task_checkbox_{i}"
    )


    # ---------- RECOVERY SUPPORT ----------

    st.subheader("🚦 Recovery Support")

    col1, col2 = st.columns(2)

    with col1:

        st.markdown("""
        <div style="
            background: #e8f5ff;
            border-left: 6px solid #168aad;
            padding: 20px;
            border-radius: 12px;
            min-height: 130px;
        ">
            <h4 style="color: #164e63;">
                📅 Follow-up Appointment
            </h4>
            <p style="color: #35566b;">
                Your follow-up appointment status needs confirmation.
                Check your discharge paperwork or contact your healthcare team.
            </p>
        </div>
        """, unsafe_allow_html=True)

    with col2:

        st.markdown("""
        <div style="
            background: #fff8e8;
            border-left: 6px solid #e6a23c;
            padding: 20px;
            border-radius: 12px;
            min-height: 130px;
        ">
            <h4 style="color: #805719;">
                📝 Discharge Instructions
            </h4>
            <p style="color: #725b35;">
                Review your discharge instructions and contact your
                healthcare provider if anything is unclear.
            </p>
        </div>
        """, unsafe_allow_html=True)


    # ---------- TASK PROGRESS CHART ----------

    st.subheader("📈 Task Progress")

    chart = pd.DataFrame({
        "Status": ["Completed", "Pending"],
        "Tasks": [completed, total - completed]
    })

    fig = px.pie(
        chart,
        names="Status",
        values="Tasks",
        hole=0.65,
        title="Your Recovery Task Overview"
    )

    fig.update_traces(
        textinfo="label+percent",
        textfont_size=14
    )

    fig.update_layout(
        showlegend=True,
        legend_title_text="Task Status",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(t=60, b=20, l=20, r=20)
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

# ---------- DISCHARGE PLAN ----------
elif page == "Discharge Plan":

    st.title("📄 AI Discharge Plan Generator")

    st.write(
        "Transform hospital discharge instructions into a simple, "
        "organized recovery plan."
    )

    st.info(
        "Demo only: Use fictional patient information. RecoverAI "
        "summarizes the instructions provided and does not replace "
        "advice from your healthcare professional."
    )

    discharge_text = st.text_area(
        "Paste hospital discharge instructions here:",
        height=250,
        placeholder="Paste sample discharge instructions here..."
    )

    if st.button("✨ Generate Recovery Plan", type="primary"):

        if not discharge_text.strip():

            st.warning(
                "Please paste discharge instructions first."
            )

        else:

            try:

                prompt = f"""
You are RecoverAI, a healthcare recovery support assistant.

Simplify the hospital discharge instructions for a patient
returning home.

SAFETY RULES:
- Use only the information provided.
- Do not diagnose.
- Do not invent medicine names, doses, timings, symptoms,
  restrictions, or medical advice.
- Preserve medicine details exactly as written.
- Clearly state when information is not provided.
- Warning signs must only come from the supplied instructions.
- Recommend confirming unclear details with the care team.

Use these headings:

1. Recovery Summary

2. Daily Recovery Checklist
IMPORTANT: Format every task as a separate bullet starting
with "- " so RecoverAI can extract it.

3. Medicines Mentioned

4. Follow-up Appointments

5. Warning Signs

6. Questions to Ask the Care Team

HOSPITAL DISCHARGE INSTRUCTIONS:
{discharge_text}
"""

                with st.spinner(
                    "RecoverAI is analyzing the instructions..."
                ):

                    response = client.models.generate_content(
                        model="gemini-3.5-flash-lite",
                        contents=prompt
                    )

                if response.text:

                    st.session_state["ai_recovery_plan"] = response.text

                    # Extract checklist tasks
                    ai_tasks = []

                    checklist_section = response.text.split(
                        "2. Daily Recovery Checklist", 1
                    )

                    if len(checklist_section) > 1:

                        checklist_text = checklist_section[1].split(
                            "3. Medicines Mentioned", 1
                        )[0]

                        for line in checklist_text.splitlines():

                            line = line.strip()

                            if line.startswith("- [ ]"):
                                task = line[5:].strip()

                            elif line.startswith("- "):
                                task = line[2:].strip()

                            elif line.startswith("* "):
                                task = line[2:].strip()

                            else:
                                continue

                            if task:
                                ai_tasks.append(task)

                    # Save extracted tasks to Dashboard
                    if ai_tasks:

                        # Reset old checkbox states
                        for i in range(
                            len(st.session_state.tasks)
                        ):
                            st.session_state.pop(
                                f"task_checkbox_{i}",
                                None
                            )

                        st.session_state.ai_tasks = ai_tasks
                        st.session_state.tasks = ai_tasks

                        st.success(
                            f"Recovery plan generated successfully! "
                            f"{len(ai_tasks)} tasks added to Dashboard."
                        )

                    else:

                        st.warning(
                            "Plan generated, but checklist tasks "
                            "could not be extracted. Try generating again."
                        )

                else:

                    st.warning(
                        "AI returned an empty response."
                    )

            except Exception as e:

                st.error(
                    "Unable to generate recovery plan."
                )

                st.error(str(e))

    # Display saved AI recovery plan
    if "ai_recovery_plan" in st.session_state:

        st.subheader("📝 Your Recovery Plan")

        st.markdown(
            st.session_state["ai_recovery_plan"]
        )

        st.download_button(
            label="⬇️ Download Recovery Plan",
            data=st.session_state["ai_recovery_plan"],
            file_name="RecoverAI_Recovery_Plan.txt",
            mime="text/plain"
        )

# ---------- DAILY CHECK-IN ----------
elif page == "Daily Check-in":

    st.title("📝 Daily Recovery Check-in")

    st.write(
        "Tell us how you are managing at home."
    )

    feeling = st.slider(
        "How are you feeling overall today?",
        1, 10, 5
    )

    symptoms = st.text_area(
        "Any new or worsening symptoms?"
    )

    medicine = st.selectbox(
        "Were you able to obtain your prescribed medicines?",
        ["Yes", "No", "Partially", "Not applicable"]
    )

    support = st.selectbox(
        "Do you have support available?",
        ["Yes", "No", "Not sure"]
    )

    appointment = st.selectbox(
        "Is your follow-up appointment arranged?",
        ["Yes", "No", "Not sure"]
    )

    instructions = st.selectbox(
        "Do you understand your recovery instructions?",
        ["Yes", "Partially", "No"]
    )

    if st.button("Submit Check-in"):

        st.session_state.checkin = {
            "Feeling": feeling,
            "Symptoms": symptoms,
            "Medicine": medicine,
            "Support": support,
            "Appointment": appointment,
            "Instructions": instructions
        }

        st.success("Demo check-in saved!")

        st.subheader("Your Recovery Summary")

        st.write(f"Feeling score: {feeling}/10")
        st.write(f"Medicine access: {medicine}")
        st.write(f"Support: {support}")
        st.write(f"Appointment: {appointment}")
        st.write(f"Instructions: {instructions}")

        if symptoms.strip():

            st.warning(
                "You reported symptoms. Contact your healthcare "
                "professional for advice. Seek urgent care for "
                "severe or emergency symptoms."
            )

        if medicine not in ["Yes", "Not applicable"]:

            st.warning(
                "⚠️ Medication access gap reported."
            )

        if support != "Yes":

            st.warning(
                "⚠️ Support gap reported."
            )

        if appointment != "Yes":

            st.warning(
                "⚠️ Follow-up appointment needs confirmation."
            )

        if instructions != "Yes":

            st.warning(
                "⚠️ Instructions may need clarification."
            )

# ---------- RECOVERY GAPS ----------
elif page == "Recovery Gaps":

    st.title("⚠️ Recovery Gap Engine")

    st.write(
        "This section identifies possible unmet recovery needs "
        "from the demo check-in."
    )

    gaps = []

    checkin = st.session_state.checkin

    if checkin:

        if checkin.get("Medicine") not in ["Yes", "Not applicable"]:
            gaps.append(
                ("Medication access", "Contact care team/pharmacy")
            )

        if checkin.get("Support") != "Yes":
            gaps.append(
                ("Caregiver/support", "Identify available support")
            )

        if checkin.get("Appointment") != "Yes":
            gaps.append(
                ("Follow-up", "Confirm appointment")
            )

        if checkin.get("Instructions") != "Yes":
            gaps.append(
                ("Instructions", "Request clarification")
            )

        if checkin.get("Symptoms", "").strip():
            gaps.append(
                ("Reported symptoms", "Seek appropriate clinical review")
            )

    else:

        gaps = [
            ("Follow-up appointment", "Confirm appointment"),
            ("Instructions", "Review discharge instructions")
        ]

    if gaps:

        df = pd.DataFrame(
            gaps,
            columns=[
                "Identified Gap",
                "Suggested Next Step"
            ]
        )

        st.dataframe(
            df,
            use_container_width=True
        )

        st.warning(
            "These are support flags, not medical diagnoses. "
            "Clinical concerns must be reviewed by qualified professionals."
        )

    else:

        st.success(
            "No demo recovery gaps identified."
        )

# ---------- CAREGIVER VIEW ----------
elif page == "Caregiver View":

    st.title("👨‍👩‍👧 Caregiver Support View")

    st.caption(
        "Demo view — information sharing requires patient consent."
    )

    # Patient recovery progress
    st.subheader("Patient Recovery Progress")

    st.metric(
        "Recovery Tasks Completed",
        f"{completed}/{total}"
    )

    st.progress(progress / 100)

    # Dynamic caregiver recommendations
    st.subheader("🧠 Suggested Caregiver Support")

    checkin = st.session_state.get("checkin", {})

    suggestions = []

    if not checkin:

        st.info(
            "Submit a Daily Check-in to receive personalized "
            "caregiver support suggestions."
        )

    else:

        if checkin.get("Medicine") in ["No", "Partially"]:

            suggestions.append(
                "💊 Help the patient contact their healthcare "
                "team or pharmacy regarding medicine access."
            )

        if checkin.get("Support") in ["No", "Not sure"]:

            suggestions.append(
                "🏠 Check what assistance the patient needs "
                "at home and identify available support."
            )

        if checkin.get("Appointment") in ["No", "Not sure"]:

            suggestions.append(
                "📅 Help confirm the follow-up appointment "
                "with the healthcare provider."
            )

        if checkin.get("Instructions") in ["No", "Partially"]:

            suggestions.append(
                "📝 Help the patient contact their healthcare "
                "team to clarify discharge instructions."
            )

        if checkin.get("Symptoms", "").strip():

            suggestions.append(
                "⚠️ The patient reported symptoms. Encourage "
                "them to contact their healthcare professional. "
                "Urgent or severe symptoms require urgent care."
            )

        if suggestions:

            for suggestion in suggestions:
                st.warning(suggestion)

        else:

            st.success(
                "No caregiver support recommendations were "
                "identified from the latest check-in."
            )

    # Caregiver checklist
    st.subheader("🤝 Caregiver Support Checklist")

    caregiver_tasks = [
        "Help confirm follow-up appointment",
        "Check whether prescribed medicines are available",
        "Help clarify discharge instructions",
        "Check whether patient needs assistance"
    ]

    caregiver_completed = 0

    for i, task in enumerate(caregiver_tasks):

        key = f"caregiver_task_{i}"

        st.session_state.setdefault(key, False)

        st.checkbox(
            task,
            key=key
        )

        if st.session_state[key]:
            caregiver_completed += 1

    caregiver_total = len(caregiver_tasks)

    caregiver_progress = (
        caregiver_completed / caregiver_total
        if caregiver_total
        else 0
    )

    # Caregiver progress metrics
    st.subheader("📊 Caregiver Support Progress")

    col1, col2 = st.columns(2)

    col1.metric(
        "Support Tasks Completed",
        f"{caregiver_completed}/{caregiver_total}"
    )

    col2.metric(
        "Support Completion",
        f"{int(caregiver_progress * 100)}%"
    )

    st.progress(caregiver_progress)

    if caregiver_completed == caregiver_total:

        st.success(
            "All caregiver support tasks are marked complete."
        )

    elif caregiver_completed > 0:

        st.info(
            "Caregiver support is partially completed."
        )

    else:

        st.info(
            "Caregiver support tasks are yet to be completed."
        )

    st.info(
        "Caregivers should receive only the information "
        "the patient has agreed to share."
    )
# ---------- ANALYTICS ----------
elif page == "Analytics":

    st.title("📊 Recovery Analytics")

    # Task calculations
    total = len(st.session_state.tasks)

    completed = sum(
        st.session_state.get(f"task_checkbox_{i}", False)
        for i in range(total)
    )

    progress = (
        int((completed / total) * 100)
        if total
        else 0
    )

    # Task progress chart
    df = pd.DataFrame({
        "Task Status": ["Completed", "Pending"],
        "Count": [completed, total - completed]
    })

    fig = px.bar(
        df,
        x="Task Status",
        y="Count",
        title="Recovery Task Completion"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    # Analytics metrics
    c1, c2, c3 = st.columns(3)

    c1.metric("Total Tasks", total)
    c2.metric("Completed", completed)
    c3.metric("Completion Rate", f"{progress}%")

    # Dynamic care gap display
    st.subheader("⚠️ Current Care Gaps")

    st.metric(
        "Identified Care Gaps",
        care_gaps
    )

    # Latest check-in
    if st.session_state.checkin:

        st.subheader("📝 Latest Check-in")

        st.json(
            st.session_state.checkin
        )

    else:

        st.info(
            "No check-in submitted yet."
        )

    # Recovery progress
    st.subheader("Recovery Progress")

    st.progress(progress / 100)

    st.write(
        f"{completed} out of {total} recovery tasks completed."
    )