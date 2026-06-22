import os
import re
import streamlit as st


from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from pypdf import PdfReader
import sqlite3
from datetime import datetime

load_dotenv()

# =========================
# DATABASE
# =========================

def init_db():

    conn = sqlite3.connect("applications.db")

    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS applications(

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        name TEXT,

        email TEXT,

        position TEXT,

        cv_name TEXT,

        cv_text TEXT,

        upload_date TEXT

    )
    """)

    conn.commit()

    conn.close()


init_db()

# =========================
# PAGE CONFIG
# =========================
st.set_page_config(
    page_title="NIT AI HR Platform",
    layout="wide",
    page_icon="🏢"
)

# =========================
# PROFESSIONAL UI THEME
# =========================
st.markdown("""
<style>

/* =========================
   GLOBAL BACKGROUND
========================= */
html, body, [class*="css"] {
    background-color: #1F1F1F;
    color: #E5E7EB;
    font-family: 'Segoe UI', sans-serif;
}

/* =========================
   HEADER
========================= */
.main-title {
    font-size: 46px;
    font-weight: 900;
    text-align: center;
    background: linear-gradient(90deg, #C65A1E, #2DD4BF);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    letter-spacing: 1px;
}

.sub-title {
    text-align: center;
    color: #94A3B8;
    margin-bottom: 25px;
    font-size: 16px;
}

/* =========================
   CARD DESIGN
========================= */
.card {
    background: #111111;
    border: 1px solid #2A2A2A;
    padding: 18px;
    border-radius: 16px;
    margin-bottom: 12px;
    box-shadow: 0 8px 22px rgba(0,0,0,0.45);
    transition: 0.3s ease;
}

.card:hover {
    border: 1px solid #2DD4BF;
    transform: translateY(-2px);
}

/* =========================
   BUTTONS (Burnt Orange + Turquoise)
========================= */
.stButton > button {
    background: linear-gradient(90deg, #C65A1E, #2DD4BF);
    color: white;
    font-weight: 700;
    border-radius: 12px;
    border: none;
    padding: 10px 18px;
    transition: 0.3s ease;
}

.stButton > button:hover {
    transform: scale(1.05);
    box-shadow: 0 0 15px rgba(45, 212, 191, 0.4);
}

/* =========================
   SIDEBAR
========================= */
section[data-testid="stSidebar"] {
    background-color: #111111;
    border-right: 1px solid #2A2A2A;
}

.css-1d391kg {
    background-color: #111111;
}

/* =========================
   INPUT BOXES
========================= */
textarea, input {
    background-color: #0B0B0B !important;
    color: #E5E7EB !important;
    border-radius: 10px !important;
    border: 1px solid #2A2A2A !important;
}

/* =========================
   HEADINGS
========================= */
h1, h2, h3 {
    color: #E5E7EB;
}

/* =========================
   SUCCESS / ALERTS
========================= */
.stSuccess {
    background-color: rgba(45, 212, 191, 0.1);
    border: 1px solid #2DD4BF;
}

.stError {
    background-color: rgba(198, 90, 30, 0.15);
    border: 1px solid #C65A1E;
}

</style>
""", unsafe_allow_html=True)

# =========================
# HEADER
# =========================
st.markdown("""
<div class="main-title">NIT AI HR MANAGEMENT PLATFORM</div>
<div class="sub-title">AI Recruitment • Resume Intelligence • Employee Assistant</div>
""", unsafe_allow_html=True)

# =========================
# LLM
# =========================
llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    api_key=os.getenv("GROQ_API_KEY")
)

# =========================
# SESSION STATE
# =========================
if "auth" not in st.session_state:
    st.session_state.auth = False

if "chat" not in st.session_state:
    st.session_state.chat = []

if "recruiter_chat" not in st.session_state:
    st.session_state.recruiter_chat = []
    

# =========================
# PDF READER
# =========================
def read_pdf(file):
    text = ""
    pdf = PdfReader(file)
    for page in pdf.pages:
        if page.extract_text():
            text += page.extract_text()
    return text

# =========================
# ATS SCORE
# =========================
def ats_score(text):
    prompt = f"""
    Score this resume out of 100.

    Return ONLY a number.

    Resume:
    {text}
    """
    res = llm.invoke(prompt)

    match = re.findall(r"\d+", res.content)
    return int(match[0]) if match else 0

# =========================
# LOGIN
# =========================
def login():
    st.subheader(" Recruiter Login")

    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Login"):
        if (
            username == os.getenv("RECRUITER_USERNAME")
            and password == os.getenv("RECRUITER_PASSWORD")
        ):
            st.session_state.auth = True
            st.success("Login successful")
            st.rerun()
        else:
            st.error("Invalid credentials")


# =========================
# APPLICANT PORTAL
# =========================

def applicant_portal():

    st.markdown("##  Job Application Portal")

    name = st.text_input("Full Name")

    email = st.text_input("Email Address")

    position = st.selectbox(

        "Position Applying For",

        [

            "Software Developer",

            "Data Analyst",

            "HR Specialist",

            "Business Analyst",

            "Project Manager",

            "Network Engineer"

        ]

    )

    cv = st.file_uploader(

        "Upload CV",

        type=["pdf"],

        key="applicant_cv"

    )

    if st.button("Submit Application"):

        if not name:

            st.error("Enter your name")

            return

        if not email:

            st.error("Enter your email")

            return

        if not cv:

            st.error("Upload a CV")

            return

        try:

            cv_text = read_pdf(cv)

            conn = sqlite3.connect("applications.db")

            cursor = conn.cursor()

            cursor.execute("""

            INSERT INTO applications(

                name,

                email,

                position,

                cv_name,

                cv_text,

                upload_date

            )

            VALUES(?,?,?,?,?,?)

            """,

            (

                name,

                email,

                position,

                cv.name,

                cv_text,

                datetime.now().strftime("%Y-%m-%d %H:%M")

            )

            )

            conn.commit()

            conn.close()

            st.success("✅ Application submitted successfully")

        except Exception as e:

            st.error(str(e))          

# =========================
# EMPLOYEE PORTAL
# =========================
def employee_portal():

    st.markdown("##  Employee Resume Analyzer")

    file = st.file_uploader("Upload Resume", type=["pdf"])

    if file:

        text = read_pdf(file)

        if st.button("Analyze Resume"):

            prompt = ChatPromptTemplate.from_template("""
            You are an ATS recruiter.

            Analyze this resume:

            {resume}

            Provide:
            - ATS Score
            - Skills
            - Strengths
            - Weaknesses
            - Career Advice
            """)

            chain = prompt | llm
            result = chain.invoke({"resume": text})

            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.write(result.content)
            st.markdown("</div>", unsafe_allow_html=True)

        st.divider()
        st.subheader(" Resume Chat")

        question = st.chat_input("Ask about your CV")

        if question:

            answer = llm.invoke(f"""
            You are a career coach.

            Resume:
            {text}

            Question:
            {question}
            """)

            st.session_state.chat.append({"role": "user", "content": question})
            st.session_state.chat.append({"role": "assistant", "content": answer.content})

        for msg in st.session_state.chat:
            with st.chat_message(msg["role"]):
                st.write(msg["content"])

# =========================
# RECRUITER PORTAL

# =========================

# =========================
# RECRUITER PORTAL
# =========================

def recruiter_portal():

    if not st.session_state.auth:
        login()
        return

    st.markdown("##  Recruiter Dashboard")

    # =========================
    # GET APPLICANTS
    # =========================

    conn = sqlite3.connect("applications.db")

    cursor = conn.cursor()

    cursor.execute("""

    SELECT

    name,

    email,

    position,

    cv_name,

    cv_text,

    upload_date

    FROM applications

    """)

    applications = cursor.fetchall()

    conn.close()

    # =========================
    # SHOW APPLICANTS
    # =========================

    st.subheader(" Submitted Applications")

    if len(applications) == 0:

        st.warning("No CVs uploaded yet.")

        return

    for app in applications:

        st.markdown(f"""

        <div class="card">

        <h3>{app[0]}</h3>

        <p><b>Email:</b> {app[1]}</p>

        <p><b>Position:</b> {app[2]}</p>

        <p><b>CV:</b> {app[3]}</p>

        <p><b>Date:</b> {app[5]}</p>

        </div>

        """, unsafe_allow_html=True)

    st.divider()

    # =========================
    # ANALYZE BUTTON
    # =========================

    if st.button("Analyze Candidates"):

        candidates = []

        with st.spinner("Analyzing candidates..."):

            for app in applications:

                applicant_name = app[0]

                position = app[2]

                cv_name = app[3]

                text = app[4]

                score = ats_score(text)

                analysis = llm.invoke(f"""

                Analyze this resume.

                Position:

                {position}

                Resume:

                {text}

                """)

                candidates.append({

                    "name": applicant_name,

                    "position": position,

                    "file": cv_name,

                    "text": text,

                    "score": score,

                    "analysis": analysis.content

                })

        # =========================
        # SORT
        # =========================

        candidates = sorted(

            candidates,

            key=lambda x: x["score"],

            reverse=True

        )

        # =========================
        # TOP CANDIDATE
        # =========================

        best = candidates[0]

        st.markdown(f"""

        <div class="card" style="border:2px solid #10B981;">

        <h2>🏆 Top Candidate</h2>

        <h3>{best['name']}</h3>

        <p><b>Position:</b> {best['position']}</p>

        <p><b>Score:</b> {best['score']}/100</p>

        </div>

        """, unsafe_allow_html=True)

        st.divider()

        # =========================
        # RANKINGS
        # =========================

        st.subheader(" Candidate Rankings")

        for i, c in enumerate(candidates, 1):

            st.markdown(f"""

            <div class="card">

            <h3> Rank {i}: {c['name']}</h3>

            <p><b>Position:</b> {c['position']}</p>

            <p><b>ATS Score:</b> {c['score']}/100</p>

            </div>

            """, unsafe_allow_html=True)

        st.divider()

        # =========================
        # AI FINAL DECISION
        # =========================

        comparison = "\n\n".join(

            f"""

            Candidate: {c['name']}

            Position: {c['position']}

            Resume:

            {c['text']}

            """

            for c in candidates

        )

        final = llm.invoke(f"""

        You are a senior HR recruiter.

        Compare all candidates.

        Rank them.

        Choose the best candidate.

        Explain your reasoning.

        Candidates:

        {comparison}

        """)

        st.markdown("##  AI Final Decision")

        st.write(final.content)
        

        # =========================
        # BEST CANDIDATE
        # =========================
        best = candidates[0]

        st.markdown(f"""
        <div class="card" style="border:2px solid #10B981;">
        <h2>🏆 Top Candidate</h2>
        <h3>{best['name']}</h3>
        <p><b>Score:</b> {best['score']}/100</p>
        </div>
        """, unsafe_allow_html=True)

        st.divider()
        
        # =========================
        # RANKING
        # =========================
        st.subheader(" Candidate Rankings")

        for i, c in enumerate(candidates, 1):
            st.markdown(f"""
            <div class="card">
            <h3>🏅 Rank {i}: {c['name']}</h3>
            <p><b>ATS Score:</b> {c['score']}/100</p>
            </div>
            """, unsafe_allow_html=True)

        st.divider()

        # =========================
        # AI DECISION
        # =========================
        comparison = "\n\n".join(
            f"{c['name']}: {c['text']}" for c in candidates
        )

        final = llm.invoke(f"""
        You are a senior HR recruiter.

        Compare all candidates and choose the best one.

        Explain clearly.

        Candidates:
        {comparison}
        """)

        st.markdown("##  AI Final Decision")
        st.write(final.content)


        

# =========================
# PROFESSIONAL SIDEBAR NAVIGATION
# =========================
st.sidebar.markdown("""
<style>

/* Sidebar base */
section[data-testid="stSidebar"] {
    background-color: #111111;
    border-right: 1px solid #2A2A2A;
}

/* Title */
.sidebar-title {
    font-size: 24px;
    font-weight: 800;
    color: #C65A1E; /* Burnt Orange */
    margin-bottom: 5px;
}

/* Subtitle */
.sidebar-subtitle {
    font-size: 13px;
    color: #94A3B8; /* Slate Grey */
    margin-bottom: 20px;
}

/* Radio container */
div[role="radiogroup"] > label {
    background-color: #1F1F1F; /* Charcoal Grey */
    border: 1px solid #2A2A2A;
    padding: 10px;
    border-radius: 10px;
    margin-bottom: 8px;
    transition: all 0.25s ease-in-out;
}

/* Hover effect */
div[role="radiogroup"] > label:hover {
    border: 1px solid #2DD4BF; /* Soft Turquoise */
    transform: translateX(3px);
}

/* Selected option */
div[role="radiogroup"] input:checked + div {
    background: linear-gradient(90deg, #C65A1E, #2DD4BF);
    color: white !important;
    border-radius: 10px;
    font-weight: 600;
}

/* Divider */
.sidebar-divider {
    border-top: 1px solid #2A2A2A;
    margin: 15px 0;
}

</style>
""", unsafe_allow_html=True)

# =========================
# HEADER
# =========================
st.sidebar.markdown('<div class="sidebar-title">🏢 NIT HR Platform</div>', unsafe_allow_html=True)
st.sidebar.markdown('<div class="sidebar-subtitle"></div>', unsafe_allow_html=True)

st.sidebar.markdown('<div class="sidebar-divider"></div>', unsafe_allow_html=True)

# =========================
# NAVIGATION
# =========================
portal = st.sidebar.radio(

    "Select Portal",

    [

        " Applicant Portal",

        " Employee Portal",

        " Recruiter Portal"

    ]

)

# =========================
# SYSTEM INFO CARD
# =========================
st.sidebar.markdown("""

""", unsafe_allow_html=True)

# =========================
# ROUTING (UNCHANGED LOGIC)
# =========================
if portal == " Applicant Portal":

    applicant_portal()

elif portal == " Employee Portal":

    employee_portal()

else:

    recruiter_portal()