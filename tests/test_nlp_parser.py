from app.utils.nlp_parser import (
    detect_entity,
    parse_command,
    parse_project_command,
    parse_resource_command,
    parse_task_command,
    parse_team_member_command,
)


def test_project_parse_extracts_structured_fields():
    payload, warnings, name = parse_project_command(
        "Create a project called Smart Campus App to automate parking allocation, "
        "category AI, technology stack Python and OpenCV, deadline 2026-09-01, "
        "status Active, priority High"
    )
    assert payload["name"] == "Smart Campus App"
    assert payload["problem_statement"] == "parking allocation"
    assert payload["category"] == "AI"
    assert payload["technology_stack"] == "Python and OpenCV"
    assert payload["deadline"] == "2026-09-01"
    assert payload["status"] == "Active"
    assert payload["priority"] == "High"
    assert name == "Smart Campus App"


def test_project_parse_handles_github_link_and_dates():
    payload, warnings, _ = parse_project_command(
        "Add a project named Health Tracker that solves heart monitoring using React "
        "and Django with github link https://github.com/health/tracker "
        "start date 2026-08-10 deadline 2026-12-20"
    )
    assert payload["name"] == "Health Tracker"
    assert payload["problem_statement"] == "heart monitoring"
    assert payload["github_link"] == "https://github.com/health/tracker"
    assert payload["start_date"] == "2026-08-10"
    assert payload["deadline"] == "2026-12-20"
    assert payload["status"] == "Planning"


def test_project_parse_defaults_status_priority():
    payload, warnings, _ = parse_project_command(
        "Project Eco App digitize waste segregation, category Sustainability, "
        "tech stack Flutter, priority Medium"
    )
    assert payload["name"] == "Project Eco App digitize waste segregation"
    assert payload["category"] == "Sustainability"
    assert payload["technology_stack"] == "Flutter"
    assert payload["priority"] == "Medium"
    assert payload["status"] == "Planning"


def test_project_parse_extracts_creator():
    payload, warnings, _ = parse_project_command(
        "Create a project named AI Scheduler for exam scheduling created by Maya Chen"
    )
    assert payload["created_by_name"] == "Maya Chen"


def test_team_member_parse_extracts_contact_and_role():
    payload, warnings, name = parse_team_member_command(
        "Add a team member named Priya Shah, email priya@hackathon.com, "
        "phone +1-555-2222, role Designer, skills Figma and UI UX, "
        "for project Accessible AI Assistant"
    )
    assert payload["name"] == "Priya Shah"
    assert payload["email"] == "priya@hackathon.com"
    assert payload["phone"] == "+1-555-2222"
    assert payload["role"] == "Designer"
    assert payload["skills"] == "Figma and UI UX"
    assert payload["project"] == "Accessible AI Assistant"


def test_team_member_parse_email_fallback():
    payload, warnings, _ = parse_team_member_command(
        "Add team member Tom Smith email tom@example.com"
    )
    assert payload["name"] == "Tom Smith"
    assert payload["email"] == "tom@example.com"


def test_task_parse_extracts_attributes():
    payload, warnings, _ = parse_task_command(
        "Create a task titled Finalize onboarding flow like polishing the forms "
        "assigned to Maya Chen for project Accessible AI Assistant "
        "deadline 2026-08-20, priority High, status In Progress"
    )
    assert payload["title"] == "Finalize onboarding flow"
    assert payload["description"] == "polishing the forms"
    assert payload["assigned_to"] == "Maya Chen"
    assert payload["project"] == "Accessible AI Assistant"
    assert payload["deadline"] == "2026-08-20"
    assert payload["status"] == "In Progress"
    assert payload["priority"] == "High"


def test_task_parse_requires_no_extra_fields():
    payload, warnings, _ = parse_task_command("Add task Fix landing page bug deadline 2026-08-01")
    assert payload["title"] == "Fix landing page bug"
    assert payload["deadline"] == "2026-08-01"
    assert payload["status"] == "Pending"
    assert payload["priority"] == "Medium"


def test_resource_parse_extracts_type_link_project():
    payload, warnings, _ = parse_resource_command(
        "Add a resource named Figma Design System of type Design "
        "link https://figma.com/design for project Smart Campus App"
    )
    assert payload["name"] == "Figma Design System"
    assert payload["type"] == "Design"
    assert payload["link"] == "https://figma.com/design"
    assert payload["project"] == "Smart Campus App"


def test_resource_parse_defaults_type():
    payload, warnings, _ = parse_resource_command(
        "Create a resource called API Docs with link https://api.example.com/docs project 1"
    )
    assert payload["name"] == "API Docs"
    assert payload["type"] == "Link"
    assert payload["link"] == "https://api.example.com/docs"
    assert payload["project"] == "1"


def test_detect_entity_resolves_kind():
    assert detect_entity("Create a project named X") == "project"
    assert detect_entity("Add a team member named Y") == "team"
    assert detect_entity("Create a task titled Z") == "task"
    assert detect_entity("Add a resource named W") == "resource"
    assert detect_entity("Hello there") is None


def test_parse_command_dispatches_by_earliest_entity():
    payload, warnings, _ = parse_command(
        "Create a task called Improve README for project Eco App"
    )
    assert payload["title"] == "Improve README"
    assert payload["project"] == "Eco App"