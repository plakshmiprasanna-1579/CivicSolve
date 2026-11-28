
import streamlit as st
import requests
import html
import textwrap

# =====================================================
# CIVICSOLVE ADMIN PANEL
# =====================================================

API_URL = "https://civicsolve-backend-ix6c.onrender.com"

st.set_page_config(
    page_title="CivicSolve Admin",
    page_icon="🏙️",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =====================================================
# HTML RENDER HELPER
# =====================================================

def render_html(content):
    st.html(textwrap.dedent(content).strip())


# =====================================================
# CUSTOM CSS
# =====================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: Inter, sans-serif;
}

.stApp {
    background: #0b1120;
    color: #e8eef8;
}

[data-testid="stSidebar"] {
    background: #101a2d;
    border-right: 1px solid #293b55;
}

[data-testid="stSidebar"] > div {
    padding-top: 25px;
}

.brand {
    font-size: 27px;
    font-weight: 800;
    color: white;
}

.brand span {
    color: #20c9a6;
}

.brand-sub {
    color: #8292aa;
    font-size: 11px;
    letter-spacing: 2px;
    margin-top: 5px;
    margin-bottom: 25px;
}

.page-title {
    color: #f4f7fc;
    font-size: 30px;
    font-weight: 800;
    margin-bottom: 5px;
}

.page-subtitle {
    color: #91a0b8;
    font-size: 14px;
    margin-bottom: 25px;
}

.section-title {
    color: #f4f7fc;
    font-size: 19px;
    font-weight: 700;
    margin-top: 15px;
    margin-bottom: 15px;
}

.metric-card {
    background: linear-gradient(145deg, #1b2b43, #132037);
    border: 1px solid #293b55;
    border-radius: 14px;
    padding: 19px;
    min-height: 125px;
    margin-bottom: 12px;
}

.metric-icon {
    font-size: 22px;
}

.metric-label {
    color: #9aabc0;
    font-size: 13px;
    margin-top: 9px;
}

.metric-value {
    color: white;
    font-size: 30px;
    font-weight: 800;
    margin-top: 4px;
}

.panel {
    background: #142137;
    border: 1px solid #293b55;
    border-radius: 14px;
    padding: 20px;
    margin-bottom: 15px;
}

.muted {
    color: #91a0b8;
    font-size: 13px;
}

.stButton > button {
    background: #20b99b;
    color: #071b1a;
    border: none;
    border-radius: 9px;
    font-weight: 700;
    min-height: 42px;
}

.stButton > button:hover {
    background: #35d5b5;
    color: #071b1a;
}

.stTextInput input, .stTextArea textarea {
    background: #142137;
    color: white;
    border: 1px solid #30425c;
    border-radius: 9px;
}

div[data-baseweb="select"] > div {
    background: #142137;
    border-color: #30425c;
}

hr {
    border-color: #293b55;
}

[data-testid="stMetric"] {
    background: #142137;
    border: 1px solid #293b55;
    padding: 15px;
    border-radius: 12px;
}

[data-testid="stMetricLabel"] {
    color: #9aabc0;
}

[data-testid="stMetricValue"] {
    color: white;
}
</style>
""", unsafe_allow_html=True)


# =====================================================
# SESSION STATE
# =====================================================

if "admin_token" not in st.session_state:
    st.session_state.admin_token = None

if "admin_user" not in st.session_state:
    st.session_state.admin_user = None


def get_headers():
    return {
        "Authorization": f"Bearer {st.session_state.admin_token}"
    }


def logout():
    st.session_state.admin_token = None
    st.session_state.admin_user = None
    st.rerun()


# =====================================================
# CUSTOM BAR CHART
# =====================================================

def custom_bar_chart(data):

    if not data:
        st.info("No chart data available.")
        return

    values = {}

    for label, value in data.items():
        try:
            values[str(label)] = max(0, float(value))
        except (ValueError, TypeError):
            values[str(label)] = 0

    maximum = max(values.values(), default=1) or 1

    chart = """
    <div style="
        background:#142137;
        border:1px solid #293b55;
        padding:22px;
        border-radius:14px;
    ">
    """

    for label, value in values.items():

        percentage = value / maximum * 100

        chart += f"""
        <div style="margin-bottom:19px;">
            <div style="
                display:flex;
                justify-content:space-between;
                color:#e8eef8;
                font-size:13px;
                margin-bottom:8px;
            ">
                <span>{html.escape(label)}</span>
                <b>{value:g}</b>
            </div>

            <div style="
                background:#293b55;
                height:11px;
                border-radius:10px;
                overflow:hidden;
            ">
                <div style="
                    background:linear-gradient(90deg,#159e91,#25d5b1);
                    width:{percentage}%;
                    height:11px;
                    border-radius:10px;
                "></div>
            </div>
        </div>
        """

    chart += "</div>"

    render_html(chart)


# =====================================================
# CUSTOM HTML TABLE
# =====================================================

def custom_table(rows):

    if not rows:
        st.info("No records available.")
        return

    columns = list(rows[0].keys())

    table = """
    <div style="
        overflow-x:auto;
        border:1px solid #293b55;
        border-radius:12px;
        margin-bottom:15px;
    ">
    <table style="
        width:100%;
        border-collapse:collapse;
        background:#142137;
        color:#e8eef8;
        font-size:13px;
    ">
    <thead><tr>
    """

    for column in columns:

        table += f"""
        <th style="
            padding:14px;
            text-align:left;
            background:#1c2c44;
            color:#20c9a6;
            border-bottom:1px solid #354761;
            white-space:nowrap;
        ">
            {html.escape(str(column).replace("_", " ").title())}
        </th>
        """

    table += "</tr></thead><tbody>"

    for row in rows:

        table += "<tr>"

        for column in columns:

            value = row.get(column, "")

            if isinstance(value, (dict, list)):
                value = str(value)

            safe_value = html.escape(
                str(value if value is not None else "")
            )

            if column == "status":

                colors = {
                    "Pending": "#f6c66c",
                    "In Progress": "#72c5ff",
                    "Resolved": "#65dfae"
                }

                color = colors.get(str(value), "#d5deeb")

                safe_value = (
                    f'<span style="color:{color};font-weight:700;">'
                    f'{safe_value}</span>'
                )

            table += f"""
            <td style="
                padding:13px;
                border-bottom:1px solid #293b55;
                color:#d5deeb;
                white-space:normal;
            ">
                {safe_value}
            </td>
            """

        table += "</tr>"

    table += "</tbody></table></div>"

    render_html(table)


# =====================================================
# API FUNCTIONS
# =====================================================

def get_statistics():

    response = requests.get(
        f"{API_URL}/api/admin/statistics",
        headers=get_headers(),
        timeout=10
    )

    if response.status_code in (401, 403):
        logout()

    response.raise_for_status()

    return response.json()["statistics"]


def get_problems():

    response = requests.get(
        f"{API_URL}/api/problems",
        timeout=10
    )

    response.raise_for_status()

    return response.json()["problems"]


def update_status(problem_id, new_status, note):

    response = requests.patch(
        f"{API_URL}/api/admin/problems/{problem_id}/status",
        headers=get_headers(),
        json={
            "status": new_status,
            "note": note
        },
        timeout=10
    )

    if response.status_code in (401, 403):
        logout()

    if response.status_code == 200:
        return True

    try:
        message = response.json().get("error", "Update failed.")
    except ValueError:
        message = "Update failed."

    st.error(message)

    return False


def get_history(problem_id):

    response = requests.get(
        f"{API_URL}/api/admin/problems/{problem_id}/history",
        headers=get_headers(),
        timeout=10
    )

    if response.status_code in (401, 403):
        logout()

    response.raise_for_status()

    return response.json()["history"]


# =====================================================
# LOGIN PAGE
# =====================================================

def login_page():

    st.markdown("<br><br>", unsafe_allow_html=True)

    left, center, right = st.columns([1, 1.15, 1])

    with center:

        render_html("""
        <div class="panel" style="text-align:center;padding:30px;">
            <div style="font-size:48px;">🏙️</div>
            <div class="brand">Civic<span>Solve</span></div>
            <p class="muted">COMMUNITY ADMINISTRATION PORTAL</p>
        </div>
        """)

        st.markdown("### Admin Sign In")

        st.write("Access your administration dashboard.")

        with st.form("admin_login"):

            email = st.text_input(
                "Email Address",
                placeholder="Enter your email address"
            )

            password = st.text_input(
                "Password",
                type="password",
                placeholder="Enter your password"
            )

            submitted = st.form_submit_button(
                "Sign In",
                use_container_width=True
            )

            if submitted:

                if not email.strip() or not password:
                    st.warning("Please enter both email and password.")

                else:

                    try:

                        response = requests.post(
                            f"{API_URL}/api/login",
                            json={
                                "email": email.strip(),
                                "password": password
                            },
                            timeout=10
                        )

                        data = response.json()

                        if response.status_code == 200:

                            if data["user"]["role"] != "admin":
                                st.error("Admin access only.")

                            else:
                                st.session_state.admin_token = data["access_token"]
                                st.session_state.admin_user = data["user"]

                                st.success("Login successful!")
                                st.rerun()

                        else:
                            st.error(
                                data.get("error", "Login failed.")
                            )

                    except requests.RequestException:
                        st.error(
                            "Cannot connect to CivicSolve backend."
                        )

                    except (ValueError, KeyError, TypeError):
                        st.error("Invalid backend response.")


# =====================================================
# PAGE HEADER
# =====================================================

def page_header(title, description):

    render_html(f"""
    <div class="page-title">{html.escape(title)}</div>
    <div class="page-subtitle">{html.escape(description)}</div>
    """)


# =====================================================
# METRIC CARD
# =====================================================

def metric_card(label, value, icon):

    render_html(f"""
    <div class="metric-card">
        <div class="metric-icon">{html.escape(str(icon))}</div>
        <div class="metric-label">{html.escape(str(label))}</div>
        <div class="metric-value">{html.escape(str(value))}</div>
    </div>
    """)


# =====================================================
# REPORT TABLE
# =====================================================

def report_table(problems):

    columns = [
        "problem_id",
        "title",
        "category",
        "location",
        "status",
        "reported_by",
        "votes",
        "created_at"
    ]

    rows = [
        {
            key: problem.get(key)
            for key in columns
        }
        for problem in problems
    ]

    custom_table(rows)


# =====================================================
# SIDEBAR
# =====================================================

def sidebar():

    with st.sidebar:

        render_html("""
        <div class="brand">
            🏙️ Civic<span>Solve</span>
        </div>
        <div class="brand-sub">
            ADMINISTRATION PANEL
        </div>
        """)

        st.markdown("---")

        selected_page = st.radio(
            "NAVIGATION",
            [
                "Dashboard",
                "All Reports",
                "Analytics",
                "Manage Reports"
            ],
            label_visibility="visible"
        )

        st.markdown("---")

        st.markdown("### Admin Profile")

        st.write(
            f"👤 {st.session_state.admin_user['name']}"
        )

        st.caption(
            st.session_state.admin_user["email"]
        )

        if st.button("↪ Logout", use_container_width=True):
            logout()

        return selected_page


# =====================================================
# DASHBOARD PAGE
# =====================================================

def dashboard_page(stats, problems):

    page_header(
        "Dashboard Overview",
        "Monitor community activity and platform performance."
    )

    render_html("""
    <div class="section-title">Platform Statistics</div>
    """)

    col1, col2, col3 = st.columns(3)

    with col1:
        metric_card("Total Users", stats["total_users"], "👥")

    with col2:
        metric_card("Total Reports", stats["total_problems"], "📋")

    with col3:
        metric_card("Total Votes", stats["total_votes"], "🗳️")

    col4, col5 = st.columns(2)

    with col4:
        metric_card("Total Comments", stats["total_comments"], "💬")

    with col5:
        metric_card("Suggested Solutions", stats["total_solutions"], "💡")

    st.markdown("---")

    render_html("""
    <div class="section-title">Report Status Overview</div>
    """)

    status_data = stats["problems_by_status"]

    status_values = {
        "Pending": status_data.get("Pending", 0),
        "In Progress": status_data.get("In Progress", 0),
        "Resolved": status_data.get("Resolved", 0)
    }

    a, b, c = st.columns(3)

    a.metric("🟡 Pending", status_values["Pending"])
    b.metric("🔵 In Progress", status_values["In Progress"])
    c.metric("🟢 Resolved", status_values["Resolved"])

    custom_bar_chart(status_values)

    st.markdown("---")

    left, right = st.columns(2)

    with left:

        st.markdown("### Category Analytics")

        category_data = stats["problems_by_category"]

        category_values = {
            item["category"]: item["total"]
            for item in category_data
        }

        if category_values:
            custom_bar_chart(category_values)
        else:
            st.info("No category data available.")

    with right:

        st.markdown("### Community Engagement")

        activity = {
            "Votes": stats["total_votes"],
            "Comments": stats["total_comments"],
            "Solutions": stats["total_solutions"]
        }

        custom_bar_chart(activity)

    st.markdown("---")

    st.markdown("### Recent Community Reports")

    if problems:

        recent = sorted(
            problems,
            key=lambda p: str(p.get("created_at", "")),
            reverse=True
        )[:5]

        report_table(recent)

    else:
        st.info("No reports available.")


# =====================================================
# ALL REPORTS PAGE
# =====================================================

def reports_page(problems):

    page_header(
        "Community Reports",
        "Search and explore all reported community challenges."
    )

    if not problems:
        st.info("No community reports available.")
        return

    search = st.text_input(
        "Search Reports",
        placeholder="Enter title or location..."
    )

    status_filter = st.selectbox(
        "Filter by Status",
        ["All", "Pending", "In Progress", "Resolved"]
    )

    categories = sorted({
        str(p.get("category", "Other"))
        for p in problems
    })

    category_filter = st.selectbox(
        "Filter by Category",
        ["All"] + categories
    )

    filtered = []

    for problem in problems:

        title = str(problem.get("title", "")).lower()
        location = str(problem.get("location", "")).lower()

        matches_search = (
            not search
            or search.lower() in title
            or search.lower() in location
        )

        matches_status = (
            status_filter == "All"
            or problem.get("status") == status_filter
        )

        matches_category = (
            category_filter == "All"
            or problem.get("category") == category_filter
        )

        if matches_search and matches_status and matches_category:
            filtered.append(problem)

    st.markdown("---")

    st.write(
        f"Showing {len(filtered)} of {len(problems)} reports"
    )

    if filtered:
        report_table(filtered)
    else:
        st.warning("No matching reports found.")


# =====================================================
# ANALYTICS PAGE
# =====================================================

def analytics_page(stats):

    page_header(
        "Platform Analytics",
        "Analyse report distribution and community engagement."
    )

    status_data = stats["problems_by_status"]

    status_values = {
        "Pending": status_data.get("Pending", 0),
        "In Progress": status_data.get("In Progress", 0),
        "Resolved": status_data.get("Resolved", 0)
    }

    st.markdown("### Report Status Distribution")

    custom_bar_chart(status_values)

    st.markdown("---")

    st.markdown("### Category-wise Reports")

    category_data = stats["problems_by_category"]

    category_values = {
        item["category"]: item["total"]
        for item in category_data
    }

    if category_values:
        custom_bar_chart(category_values)
    else:
        st.info("No category data available.")

    st.markdown("---")

    st.markdown("### Community Engagement")

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Votes", stats["total_votes"])
    col2.metric("Total Comments", stats["total_comments"])
    col3.metric("Total Solutions", stats["total_solutions"])


# =====================================================
# MANAGE REPORTS PAGE
# =====================================================

def manage_reports_page(problems):

    page_header(
        "Manage Reports",
        "Update community report status and review administrative history."
    )

    if not problems:
        st.info("No reports available.")
        return

    options = {
        f"#{p['problem_id']} - {p['title']}": p["problem_id"]
        for p in problems
    }

    selected = st.selectbox(
        "Select Community Report",
        list(options.keys())
    )

    selected_id = options[selected]

    current = next(
        p for p in problems
        if p["problem_id"] == selected_id
    )

    st.markdown("### Report Details")

    render_html(f"""
    <div class="panel">
        <h3 style="color:white;">
            {html.escape(str(current.get('title', 'Untitled')))}
        </h3>
        <p class="muted">Report ID: #{selected_id}</p>
        <p style="color:#d5deeb;">
            {html.escape(str(current.get('description', 'No description')))}
        </p>
        <p class="muted">
            Category: {html.escape(str(current.get('category', 'N/A')))}
        </p>
        <p class="muted">
            Location: {html.escape(str(current.get('location', 'N/A')))}
        </p>
        <p style="color:#20c9a6;font-weight:700;">
            Current Status: {html.escape(str(current.get('status', 'Pending')))}
        </p>
    </div>
    """)

    st.markdown("### Update Report Status")

    statuses = [
        "Pending",
        "In Progress",
        "Resolved"
    ]

    current_status = current.get("status", "Pending")

    new_status = st.selectbox(
        "New Status",
        statuses,
        index=statuses.index(current_status)
        if current_status in statuses else 0
    )

    note = st.text_area(
        "Admin Note",
        max_chars=500,
        placeholder="Enter reason for the status update..."
    )

    if st.button("Save Status Update", use_container_width=True):

        if new_status == current_status:
            st.warning("Please select a different status.")

        elif update_status(selected_id, new_status, note):
            st.success("Report status updated successfully!")
            st.rerun()

    st.markdown("---")

    st.markdown("### Status History")

    if st.button("View Report History", use_container_width=True):

        try:

            history = get_history(selected_id)

            if history:
                custom_table(history)
            else:
                st.info("No status history available.")

        except requests.RequestException as error:
            st.error(f"Unable to load history: {error}")


# =====================================================
# APPLICATION ENTRY POINT
# =====================================================

if st.session_state.admin_token is None:

    login_page()

else:

    try:

        selected_page = sidebar()

        stats = get_statistics()

        problems = get_problems()

        if selected_page == "Dashboard":
            dashboard_page(stats, problems)

        elif selected_page == "All Reports":
            reports_page(problems)

        elif selected_page == "Analytics":
            analytics_page(stats)

        elif selected_page == "Manage Reports":
            manage_reports_page(problems)

    except requests.ConnectionError:

        st.error(
            "Cannot connect to CivicSolve backend. "
            "Please start Flask server."
        )

    except requests.Timeout:

        st.error("Backend request timed out.")

    except requests.RequestException as error:

        st.error(f"Unable to load dashboard: {error}")

    except (KeyError, TypeError, ValueError) as error:

        st.error(f"Unexpected dashboard data: {error}")
