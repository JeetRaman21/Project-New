import os
import streamlit as st
import json
from mentor_engine import get_mentor_guidance

# Configure Streamlit Page
st.set_page_config(
    page_title="LPU AI Placement Mentor",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom LPU Theme Styles
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;800&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Outfit', sans-serif;
    }
    
    .stApp {
        background-color: #0d0f12;
        color: #e0e6ed;
    }
    
    /* Title Banner styling */
    .title-banner {
        background: linear-gradient(135deg, #f37021 0%, #a83a00 100%);
        padding: 30px;
        border-radius: 15px;
        text-align: center;
        margin-bottom: 25px;
        box-shadow: 0 8px 32px 0 rgba(243, 112, 33, 0.2);
    }
    .title-banner h1 {
        color: white !important;
        margin: 0;
        font-weight: 800;
        font-size: 2.8rem;
    }
    .title-banner p {
        color: #ffe0cc !important;
        margin: 5px 0 0 0;
        font-size: 1.2rem;
    }
    
    /* Card Styles */
    .dashboard-card {
        background-color: #161b22;
        border: 1px solid #30363d;
        border-radius: 12px;
        padding: 20px;
        margin-bottom: 15px;
        transition: transform 0.2s, box-shadow 0.2s;
    }
    .dashboard-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(0, 0, 0, 0.4);
    }
    
    .card-title {
        color: #f37021;
        font-weight: 600;
        font-size: 1.3rem;
        margin-bottom: 15px;
        border-bottom: 1px solid #30363d;
        padding-bottom: 8px;
    }
    
    /* Tier styles */
    .tier-dream {
        border-left: 5px solid #f37021;
    }
    .tier-reach {
        border-left: 5px solid #ff9f43;
    }
    .tier-safe {
        border-left: 5px solid #1dd1a1;
    }
    
    /* Skill gap badge styles */
    .status-strong {
        color: #1dd1a1;
        font-weight: bold;
        background-color: rgba(29, 209, 161, 0.1);
        padding: 2px 8px;
        border-radius: 4px;
        border: 1px solid rgba(29, 209, 161, 0.3);
    }
    .status-medium {
        color: #ff9f43;
        font-weight: bold;
        background-color: rgba(255, 159, 67, 0.1);
        padding: 2px 8px;
        border-radius: 4px;
        border: 1px solid rgba(255, 159, 67, 0.3);
    }
    .status-weak {
        color: #ff6b6b;
        font-weight: bold;
        background-color: rgba(255, 107, 107, 0.1);
        padding: 2px 8px;
        border-radius: 4px;
        border: 1px solid rgba(255, 107, 107, 0.3);
    }
    
    /* Button design */
    .stButton>button {
        background: linear-gradient(135deg, #f37021 0%, #d35400 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 8px !important;
        padding: 12px 24px !important;
        font-weight: bold !important;
        font-size: 1rem !important;
        box-shadow: 0 4px 15px rgba(243, 112, 33, 0.2) !important;
        width: 100%;
        transition: all 0.3s ease;
    }
    .stButton>button:hover {
        transform: scale(1.02);
        box-shadow: 0 6px 20px rgba(243, 112, 33, 0.4) !important;
    }
</style>
""", unsafe_allow_html=True)

# Title Banner
st.markdown("""
<div class="title-banner">
    <h1>🎓 LPU AI Placement Mentor</h1>
    <p>Personalized Campus Placement Preparation Strategy & Roadmap System</p>
</div>
""", unsafe_allow_html=True)

# Session State Initialization
if "guidance" not in st.session_state:
    st.session_state.guidance = None
if "update_logs" not in st.session_state:
    st.session_state.update_logs = []
if "student_profile" not in st.session_state:
    st.session_state.student_profile = {}

# Sidebar inputs
st.sidebar.markdown("<h3 style='color:#f37021;'>Student Profile</h3>", unsafe_allow_html=True)

name = st.sidebar.text_input("Full Name", value="Aman Sharma")
branch = st.sidebar.selectbox("Branch / Department", ["CSE", "IT", "ECE", "EE", "Mechanical", "MCA", "BCA", "MBA"])
cgpa = st.sidebar.slider("CGPA (Current)", min_value=4.0, max_value=10.0, value=7.8, step=0.1)

# Searchable Skills selection
skills_options = ["Python", "Java", "C++", "C#", "JavaScript", "TypeScript", "HTML/CSS", "React", "Angular", "Vue", "Node.js", "Express", "Django", "Flask", "SQL", "NoSQL", "MongoDB", "PostgreSQL", "Git", "Docker", "AWS", "Azure", "GCP", "Kubernetes", "Machine Learning", "Deep Learning", "NLP", "Computer Vision", "Data Structures & Algorithms (DSA)", "System Design"]
selected_skills = st.sidebar.multiselect("Skills", options=skills_options, default=["Python", "Java", "HTML/CSS", "SQL"])
custom_skills = st.sidebar.text_input("Custom Skills (Comma separated, optional)", value="")
skills = selected_skills + [s.strip() for s in custom_skills.split(",") if s.strip()]

projects_input = st.sidebar.text_area("Projects (Comma separated)", value="Personal blog website, Student Database App")
projects = [p.strip() for p in projects_input.split(",") if p.strip()]

# Searchable Interests selection
interests_options = ["Web Development", "Cloud Computing", "Mobile App Development", "Game Development", "Artificial Intelligence", "Machine Learning", "Data Science", "Cyber Security", "DevOps", "Blockchain", "UI/UX Design", "Product Management", "Competitive Programming", "Open Source"]
selected_interests = st.sidebar.multiselect("Interests", options=interests_options, default=["Web Development", "Cloud Computing"])
custom_interests = st.sidebar.text_input("Custom Interests (Comma separated, optional)", value="")
interests = selected_interests + [i.strip() for i in custom_interests.split(",") if i.strip()]

# Searchable Target Role selection
role_options = ["SDE", "Frontend Developer", "Backend Developer", "Full Stack Developer", "Data Scientist", "Data Analyst", "Machine Learning Engineer", "DevOps Engineer", "Cloud Engineer", "Cyber Security Analyst", "QA / Testing Engineer", "Systems Engineer", "Other"]
selected_role = st.sidebar.selectbox("Target Role", options=role_options, index=0)
if selected_role == "Other":
    target_role = st.sidebar.text_input("Specify Target Role", value="Software Engineer")
else:
    target_role = selected_role

placement_goal = st.sidebar.selectbox("Placement Goal", ["dream", "highest package", "core job", "safe job"])

# Searchable Weak Areas selection
weak_areas_options = ["Data Structures & Algorithms (DSA)", "Quantitative Aptitude", "Logical Reasoning", "Verbal Ability", "System Design", "DBMS / SQL", "Operating Systems (OS)", "Computer Networks (CN)", "Communication Skills", "Coding Speed", "Resume Building", "Mock Interviews", "Mock Exams / Tests"]
selected_weak_areas = st.sidebar.multiselect("Weak Areas", options=weak_areas_options, default=["Data Structures & Algorithms (DSA)", "Quantitative Aptitude", "Coding Speed"])
custom_weak_areas = st.sidebar.text_input("Custom Weak Areas (Comma separated, optional)", value="")
weak_areas = selected_weak_areas + [w.strip() for w in custom_weak_areas.split(",") if w.strip()]

time_available = st.sidebar.slider("Available Prep Time (Hours/Day)", min_value=1, max_value=16, value=4)

# Build student profile dictionary
student_profile = {
    "name": name,
    "branch": branch,
    "cgpa": cgpa,
    "skills": skills,
    "projects": projects,
    "interests": interests,
    "target_role": target_role,
    "placement_goal": placement_goal,
    "weak_areas": weak_areas,
    "time_available_per_day": time_available
}

generate_button = st.sidebar.button("Generate Strategy & Roadmap")

if generate_button:
    st.session_state.update_logs = []  # Reset logs for new generation
    st.session_state.student_profile = student_profile
    with st.spinner("Analyzing profile and generating LPU placement strategy..."):
        try:
            guidance = get_mentor_guidance(student_profile)
            st.session_state.guidance = guidance
        except Exception as e:
            st.error(f"Error calling mentor engine: {str(e)}")

# Display guidance content
if st.session_state.guidance:
    guidance = st.session_state.guidance
    
    # 2 Column layout for top metrics / recommendations
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.markdown(f"""
        <div class="dashboard-card">
            <div class="card-title">🎯 Student Summary</div>
            <p><b>Name:</b> {name}</p>
            <p><b>Target:</b> {target_role} ({placement_goal.upper()})</p>
            <p><b>CGPA:</b> {cgpa} / 10.0</p>
            <p><b>Daily Prep Time:</b> {time_available} Hours/Day</p>
        </div>
        """, unsafe_allow_html=True)
        
    with col2:
        st.markdown("""
        <div class="dashboard-card">
            <div class="card-title">🚀 Placement Shortcuts</div>
            <ul>
                <li><b>Project-First Learning:</b> Learn complex concepts by building projects directly rather than reading documentation.</li>
                <li><b>Mock Interview Loop:</b> Complete 1 mock interview weekly to reveal critical knowledge gaps.</li>
                <li><b>Reverse Prep:</b> Target recent company-specific question sheets immediately.</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
        
    # Company Tiers Recommendations
    st.markdown("### 🏢 Tiered Company Recommendations")
    t1, t2, t3 = st.columns(3)
    rec = guidance.get("company_recommendations", {})
    
    with t1:
        st.markdown(f"""
        <div class="dashboard-card tier-dream">
            <div class="card-title" style="color:#f37021;">🔥 Dream Tier (10+ LPA)</div>
            <ul>
                {"".join(f"<li>{c}</li>" for c in rec.get("dream", [])) if rec.get("dream") else "<li>No specific dream recommendations. Boost CGPA/skills first.</li>"}
            </ul>
        </div>
        """, unsafe_allow_html=True)
        
    with t2:
        st.markdown(f"""
        <div class="dashboard-card tier-reach">
            <div class="card-title" style="color:#ff9f43;">📈 Reach Tier (5-10 LPA)</div>
            <ul>
                {"".join(f"<li>{c}</li>" for c in rec.get("reach", [])) if rec.get("reach") else "<li>No reach recommendations.</li>"}
            </ul>
        </div>
        """, unsafe_allow_html=True)
        
    with t3:
        st.markdown(f"""
        <div class="dashboard-card tier-safe">
            <div class="card-title" style="color:#1dd1a1;">🛡️ Safe Tier (3-5 LPA)</div>
            <ul>
                {"".join(f"<li>{c}</li>" for c in rec.get("safe", [])) if rec.get("safe") else "<li>No safe recommendations.</li>"}
            </ul>
        </div>
        """, unsafe_allow_html=True)
        
    # Tab Layout for Learning Path, Weekly Schedule, Aptitude, Suggestions
    tab1, tab2, tab3, tab4 = st.tabs([
        "📅 Weekly Roadmap", 
        "📚 Skill Gap & Aptitude", 
        "📝 Resume & Interview Strategy", 
        "⚡ Daily Schedule"
    ])
    
    with tab1:
        st.markdown("### 🚀 Step-by-Step Personalized Learning Roadmap")
        for week in guidance.get("learning_path", []):
            st.markdown(f"""
            <div class="dashboard-card">
                <h4 style="color:#f37021; margin-top:0;">Week {week.get('week')}: {week.get('focus')}</h4>
                <p><b>Recommended Resources:</b></p>
                <ul>
                    {"".join(f"<li>{res}</li>" for res in week.get('resources', []))}
                </ul>
            </div>
            """, unsafe_allow_html=True)
            
    with tab2:
        sc1, sc2 = st.columns([1, 1])
        with sc1:
            st.markdown("### 🔍 Skill Gap Analysis")
            st.markdown("<div class='dashboard-card'>", unsafe_allow_html=True)
            for item in guidance.get("skill_gap_analysis", []):
                status_class = f"status-{item.get('status', 'medium').lower()}"
                st.markdown(f"""
                <div style="margin-bottom:15px; border-bottom:1px solid #222; padding-bottom:8px;">
                    <div style="display:flex; justify-content:space-between; align-items:center;">
                        <b style="font-size:1.1rem; color:#e0e6ed;">{item.get('skill')}</b>
                        <span class="{status_class}">{item.get('status').upper()}</span>
                    </div>
                    <p style="margin:5px 0 0 0; color:#8b949e; font-size:0.9rem;"><b>Action:</b> {item.get('action')}</p>
                </div>
                """, unsafe_allow_html=True)
            st.markdown("</div>", unsafe_allow_html=True)
            
        with sc2:
            st.markdown("### 🧠 Aptitude Preparation Plan")
            apt = guidance.get("aptitude_plan", {})
            st.markdown(f"""
            <div class="dashboard-card">
                <div class="card-title">Daily Practice Focus</div>
                <p>{apt.get('daily', '')}</p>
                <b>Critical Topics to Master:</b>
                <ul>
                    {"".join(f"<li>{t}</li>" for t in apt.get('topics', []))}
                </ul>
            </div>
            """, unsafe_allow_html=True)
            
    with tab3:
        rc1, rc2 = st.columns([1, 1])
        with rc1:
            st.markdown("### 📄 Resume Improvement Suggestions")
            st.markdown("<div class='dashboard-card'><ul>", unsafe_allow_html=True)
            for suggestion in guidance.get("resume_feedback", []):
                st.markdown(f"<li>{suggestion}</li>", unsafe_allow_html=True)
            st.markdown("</ul></div>", unsafe_allow_html=True)
            
        with rc2:
            st.markdown("### 🎙️ Interview Strategy & Tips")
            st.markdown("<div class='dashboard-card'><ul>", unsafe_allow_html=True)
            for tip in guidance.get("interview_strategy", []):
                st.markdown(f"<li>{tip}</li>", unsafe_allow_html=True)
            st.markdown("</ul></div>", unsafe_allow_html=True)
            
    with tab4:
        st.markdown("### 🕒 Daily Study & Preparation Schedule")
        schedule = guidance.get("weekly_schedule", {})
        
        # Display schedule as cards for better aesthetics
        sc_cols = st.columns(4)
        days = [
            ("day1", "Day 1 (Monday)"),
            ("day2", "Day 2 (Tuesday)"),
            ("day3", "Day 3 (Wednesday)"),
            ("day4", "Day 4 (Thursday)"),
            ("day5", "Day 5 (Friday)"),
            ("day6", "Day 6 (Saturday)"),
            ("day7", "Day 7 (Sunday)")
        ]
        
        for idx, (key, label) in enumerate(days):
            col_idx = idx % 4
            with sc_cols[col_idx]:
                st.markdown(f"""
                <div class="dashboard-card">
                    <div style="font-weight:bold; color:#f37021; margin-bottom:8px; border-bottom:1px solid #30363d; padding-bottom:4px;">{label}</div>
                    <p style="font-size:0.95rem; margin:0;">{schedule.get(key, 'Rest/Review')}</p>
                </div>
                """, unsafe_allow_html=True)
                
    # Feedback Loop Section
    st.markdown("---")
    st.markdown("### 🔄 Adaptive Feedback Loop")
    st.markdown("""
    Use the form below to track your preparation progress. Entering completed milestones (e.g. 'Learned Linked Lists', 'CGPA updated to 8.2') will automatically regenerate your strategy and adjust your learning path.
    """)
    
    # Show history of progress
    if st.session_state.update_logs:
        st.markdown("<b>Completed Milestones:</b>")
        for log in st.session_state.update_logs:
            st.markdown(f"- ✅ {log}")
            
    progress_update = st.text_input("Report a Completed Milestone / Progress Update (e.g., 'Finished Arrays & Strings on LeetCode')", key="milestone_input")
    update_button = st.button("Submit Progress & Recalculate Roadmap")
    
    if update_button and progress_update:
        st.session_state.update_logs.append(progress_update)
        
        # Create updated profile prompt incorporating progress logs
        updated_profile = st.session_state.student_profile.copy()
        updated_profile["progress_logs"] = st.session_state.update_logs
        
        with st.spinner("Updating placement roadmap dynamically..."):
            try:
                updated_guidance = get_mentor_guidance(updated_profile)
                st.session_state.guidance = updated_guidance
                st.success("Strategy evolved successfully based on your progress!")
                st.rerun()
            except Exception as e:
                st.error(f"Error evolving strategy: {str(e)}")
                
else:
    st.info("👈 Enter your profile details in the sidebar and click **Generate Strategy & Roadmap** to begin your placement prep journey.")
