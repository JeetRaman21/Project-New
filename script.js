// Predefined searchable lists
const SKILLS_LIST = ["Python", "Java", "C++", "C#", "JavaScript", "TypeScript", "HTML/CSS", "React", "Angular", "Vue", "Node.js", "Express", "Django", "Flask", "SQL", "NoSQL", "MongoDB", "PostgreSQL", "Git", "Docker", "AWS", "Azure", "GCP", "Kubernetes", "Machine Learning", "Deep Learning", "NLP", "Computer Vision", "Data Structures & Algorithms (DSA)", "System Design"];
const INTERESTS_LIST = ["Web Development", "Cloud Computing", "Mobile App Development", "Game Development", "Artificial Intelligence", "Machine Learning", "Data Science", "Cyber Security", "DevOps", "Blockchain", "UI/UX Design", "Product Management", "Competitive Programming", "Open Source"];
const WEAK_AREAS_LIST = ["Data Structures & Algorithms (DSA)", "Quantitative Aptitude", "Logical Reasoning", "Verbal Ability", "System Design", "DBMS / SQL", "Operating Systems (OS)", "Computer Networks (CN)", "Communication Skills", "Coding Speed", "Resume Building", "Mock Interviews", "Mock Exams / Tests"];

// State Variables
let selectedSkills = ["Python", "Java", "HTML/CSS", "SQL"];
let selectedInterests = ["Web Development", "Cloud Computing"];
let selectedWeakAreas = ["Data Structures & Algorithms (DSA)", "Quantitative Aptitude", "Coding Speed"];
let updateLogs = [];
let studentProfile = {};

// Helper class to manage Custom searchable MultiSelect widget
class MultiSelect {
    constructor(elementId, optionsList, defaultSelected) {
        this.container = document.getElementById(elementId);
        this.wrapper = this.container.querySelector('.tags-wrapper');
        this.input = this.container.querySelector('.search-input');
        this.dropdown = this.container.querySelector('.dropdown-list');
        this.options = optionsList;
        this.selected = [...defaultSelected];

        this.init();
    }

    init() {
        this.renderTags();
        
        // Input key event
        this.input.addEventListener('focus', () => this.showDropdown(""));
        this.input.addEventListener('input', (e) => this.showDropdown(e.target.value));
        
        // Click outside to close dropdown
        document.addEventListener('click', (e) => {
            if (!this.container.contains(e.target)) {
                this.dropdown.style.display = 'none';
            }
        });
    }

    renderTags() {
        this.wrapper.innerHTML = "";
        this.selected.forEach(tag => {
            const badge = document.createElement('div');
            badge.className = 'tag-badge';
            badge.innerHTML = `
                <span>${tag}</span>
                <span class="remove-tag" data-val="${tag}">&times;</span>
            `;
            badge.querySelector('.remove-tag').addEventListener('click', (e) => {
                const val = e.target.getAttribute('data-val');
                this.selected = this.selected.filter(t => t !== val);
                this.renderTags();
            });
            this.wrapper.appendChild(badge);
        });
    }

    showDropdown(filter) {
        this.dropdown.innerHTML = "";
        const filtered = this.options.filter(opt => 
            opt.toLowerCase().includes(filter.toLowerCase()) && 
            !this.selected.includes(opt)
        );

        if (filtered.length === 0) {
            this.dropdown.style.display = 'none';
            return;
        }

        filtered.forEach(opt => {
            const item = document.createElement('div');
            item.textContent = opt;
            item.addEventListener('click', () => {
                this.selected.push(opt);
                this.renderTags();
                this.input.value = "";
                this.dropdown.style.display = 'none';
            });
            this.dropdown.appendChild(item);
        });

        this.dropdown.style.display = 'block';
    }

    getSelected() {
        return this.selected;
    }
}

// Instantiate searchable multiselect items on startup
let skillsMS, interestsMS, weakAreasMS;
document.addEventListener('DOMContentLoaded', () => {
    skillsMS = new MultiSelect('skills-multiselect', SKILLS_LIST, selectedSkills);
    interestsMS = new MultiSelect('interests-multiselect', INTERESTS_LIST, selectedInterests);
    weakAreasMS = new MultiSelect('weak-areas-multiselect', WEAK_AREAS_LIST, selectedWeakAreas);
    
    setupUIEvents();
});

function setupUIEvents() {
    // CGPA Slider sync
    const cgpaInput = document.getElementById('cgpa');
    const cgpaVal = document.getElementById('cgpa-val');
    cgpaInput.addEventListener('input', (e) => cgpaVal.textContent = e.target.value);
    
    // Prep time Slider sync
    const timeInput = document.getElementById('time-available');
    const timeVal = document.getElementById('time-val');
    timeInput.addEventListener('input', (e) => timeVal.textContent = e.target.value);

    // Custom Role specify fallback
    const targetRoleSelect = document.getElementById('target-role');
    const customRoleInput = document.getElementById('custom-role');
    targetRoleSelect.addEventListener('change', (e) => {
        if (e.target.value === "Other") {
            customRoleInput.classList.remove('hidden');
            customRoleInput.required = true;
        } else {
            customRoleInput.classList.add('hidden');
            customRoleInput.required = false;
        }
    });

    // Form Submit Submission
    const form = document.getElementById('profile-form');
    form.addEventListener('submit', (e) => {
        e.preventDefault();
        updateLogs = []; // Reset logs on brand new strategy generation
        document.getElementById('milestones-history').classList.add('hidden');
        document.getElementById('milestones-list').innerHTML = "";
        
        // Grab student values
        const name = document.getElementById('name').value;
        const branch = document.getElementById('branch').value;
        const cgpa = parseFloat(document.getElementById('cgpa').value);
        const projects = document.getElementById('projects').value.split(',').map(p => p.strip ? p.strip() : p.trim()).filter(p => p);
        const placementGoal = document.getElementById('placement-goal').value;
        const timeAvailable = parseInt(document.getElementById('time-available').value);
        
        let role = targetRoleSelect.value;
        if (role === "Other") {
            role = customRoleInput.value;
        }

        // Skills (multiselect list + custom text list)
        const customSkillsText = document.getElementById('custom-skills').value;
        const skillsArr = skillsMS.getSelected().concat(
            customSkillsText.split(',').map(s => s.trim()).filter(s => s)
        );

        // Interests (multiselect list + custom text list)
        const customInterestsText = document.getElementById('custom-interests').value;
        const interestsArr = interestsMS.getSelected().concat(
            customInterestsText.split(',').map(i => i.trim()).filter(i => i)
        );

        // Weak Areas (multiselect list + custom text list)
        const customWeakAreasText = document.getElementById('custom-weak-areas').value;
        const weakAreasArr = weakAreasMS.getSelected().concat(
            customWeakAreasText.split(',').map(w => w.trim()).filter(w => w)
        );

        studentProfile = {
            name: name,
            branch: branch,
            cgpa: cgpa,
            skills: skillsArr,
            projects: projects,
            interests: interestsArr,
            target_role: role,
            placement_goal: placementGoal,
            weak_areas: weakAreasArr,
            time_available_per_day: timeAvailable
        };

        generateStrategy(studentProfile);
    });

    // Setup Tabs switching
    const tabButtons = document.querySelectorAll('.tab-btn');
    tabButtons.forEach(btn => {
        btn.addEventListener('click', () => {
            tabButtons.forEach(b => b.classList.remove('active'));
            document.querySelectorAll('.tab-content').forEach(c => c.classList.remove('active'));
            
            btn.classList.add('active');
            const tabId = btn.getAttribute('data-tab');
            document.getElementById(tabId).classList.add('active');
        });
    });

    // Adaptive Loop Submit button
    const updateRoadmapBtn = document.getElementById('update-roadmap-btn');
    updateRoadmapBtn.addEventListener('click', () => {
        const milestoneInput = document.getElementById('milestone-input');
        const updateText = milestoneInput.value.trim();
        if (!updateText) return;

        updateLogs.push(updateText);
        milestoneInput.value = "";

        // Display updated logs list
        const logsContainer = document.getElementById('milestones-history');
        const logsList = document.getElementById('milestones-list');
        logsContainer.classList.remove('hidden');
        
        const logItem = document.createElement('li');
        logItem.textContent = `✅ ${updateText}`;
        logsList.appendChild(logItem);

        // Call API again with updated log milestones
        const updatedProfile = { ...studentProfile, progress_logs: updateLogs };
        generateStrategy(updatedProfile, true);
    });
}

// API Call helper
async function generateStrategy(profile, isUpdate = false) {
    const loader = document.getElementById('loader');
    const dashboard = document.getElementById('dashboard');
    const welcome = document.getElementById('welcome-message');

    // Show spinner loader
    loader.classList.remove('hidden');
    welcome.classList.add('hidden');
    if (!isUpdate) {
        dashboard.classList.add('hidden');
    }

    try {
        const response = await fetch('/api/mentor', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(profile)
        });

        if (!response.ok) {
            throw new Error(`API responded with status ${response.status}`);
        }

        const guidance = await response.json();
        renderDashboard(guidance);
        
        // Show dashboard cards
        dashboard.classList.remove('hidden');
    } catch (err) {
        alert(`Error generating roadmap: ${err.message}`);
    } finally {
        loader.classList.add('hidden');
    }
}

// Renders the API output JSON into CSS/HTML elements
function renderDashboard(guidance) {
    // Summary
    document.getElementById('sum-name').textContent = studentProfile.name;
    document.getElementById('sum-role').textContent = studentProfile.target_role;
    document.getElementById('sum-goal').textContent = studentProfile.placement_goal.toUpperCase();
    document.getElementById('sum-cgpa').textContent = studentProfile.cgpa;
    document.getElementById('sum-time').textContent = studentProfile.time_available_per_day;

    // Companies
    const rec = guidance.company_recommendations || {};
    renderList('dream-companies', rec.dream || ["No specific dream companies"]);
    renderList('reach-companies', rec.reach || ["No reach companies"]);
    renderList('safe-companies', rec.safe || ["No safe companies"]);

    // Learning Path Roadmap
    const roadmapList = document.getElementById('roadmap-list');
    roadmapList.innerHTML = "";
    (guidance.learning_path || []).forEach(week => {
        const card = document.createElement('div');
        card.className = 'dashboard-card';
        card.innerHTML = `
            <h4 style="color:#f37021; margin-top:0;">Week ${week.week}: ${week.focus}</h4>
            <p style="font-weight:600; margin-bottom:5px;">Recommended Resources:</p>
            <ul>
                ${(week.resources || []).map(r => `<li>${r}</li>`).join('')}
            </ul>
        `;
        roadmapList.appendChild(card);
    });

    // Skill Gap analysis
    const skillList = document.getElementById('skill-gap-list');
    skillList.innerHTML = "";
    (guidance.skill_gap_analysis || []).forEach(item => {
        const gapDiv = document.createElement('div');
        gapDiv.className = 'gap-item';
        gapDiv.innerHTML = `
            <div class="gap-header">
                <b style="font-size:1.05rem;">${item.skill}</b>
                <span class="skill-status-badge status-${item.status}-badge">${item.status.toUpperCase()}</span>
            </div>
            <div class="gap-action"><b>Action:</b> ${item.action}</div>
        `;
        skillList.appendChild(gapDiv);
    });

    // Aptitude card
    const apt = guidance.aptitude_plan || {};
    document.getElementById('apt-daily-desc').textContent = apt.daily || "";
    renderList('apt-topics-list', apt.topics || []);

    // Resume Suggestions
    renderList('resume-suggestions', guidance.resume_feedback || []);

    // Interview Tips
    renderList('interview-tips', guidance.interview_strategy || []);

    // Daily Weekly Schedule Grid
    const scheduleGrid = document.getElementById('schedule-grid');
    scheduleGrid.innerHTML = "";
    const sched = guidance.weekly_schedule || {};
    const dayLabels = {
        day1: "Day 1 (Monday)",
        day2: "Day 2 (Tuesday)",
        day3: "Day 3 (Wednesday)",
        day4: "Day 4 (Thursday)",
        day5: "Day 5 (Friday)",
        day6: "Day 6 (Saturday)",
        day7: "Day 7 (Sunday)"
    };

    Object.keys(dayLabels).forEach(key => {
        const item = document.createElement('div');
        item.className = 'dashboard-card';
        item.innerHTML = `
            <div style="font-weight:bold; color:#f37021; margin-bottom:8px; border-bottom:1px solid #30363d; padding-bottom:4px;">${dayLabels[key]}</div>
            <p style="font-size:0.95rem; margin:0;">${sched[key] || "Rest / Review"}</p>
        `;
        scheduleGrid.appendChild(item);
    });
}

// Simple list rendering helper
function renderList(elementId, items) {
    const ul = document.getElementById(elementId);
    ul.innerHTML = "";
    items.forEach(item => {
        const li = document.createElement('li');
        li.textContent = item;
        ul.appendChild(li);
    });
}
