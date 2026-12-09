from app.database.connection import get_connection


def log_activity(action, details):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO activity_logs (action, details) VALUES (%s, %s)",
        (action, details),
    )
    conn.commit()
    conn.close()


def seed_data():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM categories")
    if cursor.fetchone()[0] == 0:
        categories = ["AI", "Health", "Fintech", "Sustainability", "Education"]
        for category in categories:
            cursor.execute("INSERT INTO categories (name) VALUES (%s)", (category,))

    cursor.execute("SELECT COUNT(*) FROM users")
    if cursor.fetchone()[0] == 0:
        cursor.execute(
            "INSERT INTO users (name, email, password, role, phone, skills) VALUES (%s, %s, %s, %s, %s, %s)",
            ("Maya Chen", "maya@hackathon.com", "password123", "Project Lead", "+1-555-1111", "Product Strategy, Python"),
        )

    cursor.execute("SELECT COUNT(*) FROM projects")
    if cursor.fetchone()[0] == 0:
        cursor.execute("SELECT id FROM users LIMIT 1")
        user_id = cursor.fetchone()[0]
        cursor.execute("SELECT id FROM categories WHERE name = 'AI'")
        category_id = cursor.fetchone()[0]
        cursor.execute(
            "INSERT INTO projects (name, problem_statement, category_id, technology_stack, github_link, start_date, deadline, status, priority, created_by) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
            ("Accessible AI Assistant", "Create an AI assistant to improve accessibility for students with visual impairments.", category_id, "Python, CustomTkinter, MySQL", "https://github.com/example/assist", "2026-08-01", "2026-09-15", "Active", "High", user_id),
        )

    cursor.execute("SELECT COUNT(*) FROM team_members")
    if cursor.fetchone()[0] == 0:
        cursor.execute("SELECT id FROM projects LIMIT 1")
        project_id = cursor.fetchone()[0]
        cursor.execute(
            "INSERT INTO team_members (name, email, phone, role, skills, project_id) VALUES (%s, %s, %s, %s, %s, %s)",
            ("Priya Shah", "priya@hackathon.com", "+1-555-2222", "Designer", "UI/UX, Figma", project_id),
        )

    cursor.execute("SELECT COUNT(*) FROM tasks")
    if cursor.fetchone()[0] == 0:
        cursor.execute("SELECT id FROM users LIMIT 1")
        user_id = cursor.fetchone()[0]
        cursor.execute("SELECT id FROM projects LIMIT 1")
        project_id = cursor.fetchone()[0]
        cursor.execute(
            "INSERT INTO tasks (title, description, assigned_to, project_id, status, priority, deadline) VALUES (%s, %s, %s, %s, %s, %s, %s)",
            ("Finalize onboarding flow", "Polish the onboarding experience for the new desktop app modules.", user_id, project_id, "In Progress", "High", "2026-08-20"),
        )

    cursor.execute("SELECT COUNT(*) FROM resources")
    if cursor.fetchone()[0] == 0:
        cursor.execute("SELECT id FROM projects LIMIT 1")
        project_id = cursor.fetchone()[0]
        cursor.execute(
            "INSERT INTO resources (name, type, link, project_id) VALUES (%s, %s, %s, %s)",
            ("Repository", "GitHub Repository", "https://github.com/example/assist", project_id),
        )

    conn.commit()
    conn.close()
    log_activity("Seeded workspace", "Initialized starter records")


def get_dashboard_stats():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT COUNT(*) AS total_projects FROM projects")
    total_projects = cursor.fetchone()["total_projects"]
    cursor.execute("SELECT COUNT(*) AS active_projects FROM projects WHERE status = 'Active'")
    active_projects = cursor.fetchone()["active_projects"]
    cursor.execute("SELECT COUNT(*) AS pending_tasks FROM tasks WHERE status != 'Completed'")
    pending_tasks = cursor.fetchone()["pending_tasks"]
    cursor.execute("SELECT COUNT(*) AS upcoming_deadlines FROM projects WHERE deadline >= CURDATE()")
    upcoming_deadlines = cursor.fetchone()["upcoming_deadlines"]
    cursor.execute("SELECT COUNT(*) AS total_team_members FROM team_members")
    total_team_members = cursor.fetchone()["total_team_members"]
    conn.close()
    return total_projects, active_projects, pending_tasks, upcoming_deadlines, total_team_members


def get_recent_activity():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT action, details, created_at FROM activity_logs ORDER BY created_at DESC LIMIT 5")
    rows = cursor.fetchall()
    conn.close()
    return rows


def get_project_options():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT id, name FROM projects ORDER BY name")
    rows = cursor.fetchall()
    conn.close()
    return rows


def get_project_details(query):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    if str(query).strip().isdigit():
        cursor.execute(
            """
            SELECT p.*, c.name AS category_name, u.name AS owner_name
            FROM projects p
            LEFT JOIN categories c ON p.category_id = c.id
            LEFT JOIN users u ON p.created_by = u.id
            WHERE p.id = %s
            LIMIT 1
            """,
            (int(query),),
        )
    else:
        cursor.execute(
            """
            SELECT p.*, c.name AS category_name, u.name AS owner_name
            FROM projects p
            LEFT JOIN categories c ON p.category_id = c.id
            LEFT JOIN users u ON p.created_by = u.id
            WHERE p.name LIKE %s
            LIMIT 1
            """,
            (f"%{query}%",),
        )

    project = cursor.fetchone()
    if not project:
        conn.close()
        return {"project": None, "tasks": [], "team_members": [], "resources": []}

    project_id = project["id"]
    cursor.execute("SELECT * FROM tasks WHERE project_id = %s ORDER BY deadline, created_at DESC", (project_id,))
    tasks = cursor.fetchall()
    cursor.execute("SELECT * FROM team_members WHERE project_id = %s ORDER BY name", (project_id,))
    team_members = cursor.fetchall()
    cursor.execute("SELECT * FROM resources WHERE project_id = %s ORDER BY created_at DESC", (project_id,))
    resources = cursor.fetchall()
    conn.close()
    return {"project": project, "tasks": tasks, "team_members": team_members, "resources": resources}


def get_user_options():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT id, name FROM users ORDER BY name")
    rows = cursor.fetchall()
    conn.close()
    return rows


def get_category_options():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT id, name FROM categories ORDER BY name")
    rows = cursor.fetchall()
    conn.close()
    return rows


def list_projects():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        """
        SELECT p.*, c.name AS category_name, u.name AS owner_name
        FROM projects p
        LEFT JOIN categories c ON p.category_id = c.id
        LEFT JOIN users u ON p.created_by = u.id
        ORDER BY p.deadline, p.created_at DESC
        """
    )
    rows = cursor.fetchall()
    conn.close()
    return rows


def create_project(data):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO projects (name, problem_statement, category_id, technology_stack, github_link, start_date, deadline, status, priority, created_by)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """,
        (data["name"], data["problem_statement"], data["category_id"], data["technology_stack"], data["github_link"], data["start_date"], data["deadline"], data["status"], data["priority"], data["created_by"]),
    )
    conn.commit()
    conn.close()
    log_activity("Created project", data["name"])


def update_project(project_id, data):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        UPDATE projects
        SET name=%s, problem_statement=%s, category_id=%s, technology_stack=%s, github_link=%s, start_date=%s, deadline=%s, status=%s, priority=%s, created_by=%s
        WHERE id=%s
        """,
        (data["name"], data["problem_statement"], data["category_id"], data["technology_stack"], data["github_link"], data["start_date"], data["deadline"], data["status"], data["priority"], data["created_by"], project_id),
    )
    conn.commit()
    conn.close()
    log_activity("Updated project", data["name"])


def delete_project(project_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM projects WHERE id=%s", (project_id,))
    conn.commit()
    conn.close()
    log_activity("Deleted project", f"Project {project_id}")


def list_team_members():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        """
        SELECT tm.*, p.name AS project_name
        FROM team_members tm
        LEFT JOIN projects p ON tm.project_id = p.id
        ORDER BY tm.name
        """
    )
    rows = cursor.fetchall()
    conn.close()
    return rows


def create_team_member(data):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO team_members (name, email, phone, role, skills, project_id) VALUES (%s, %s, %s, %s, %s, %s)",
        (data["name"], data["email"], data["phone"], data["role"], data["skills"], data["project_id"]),
    )
    conn.commit()
    conn.close()
    log_activity("Added team member", data["name"])


def update_team_member(member_id, data):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE team_members SET name=%s, email=%s, phone=%s, role=%s, skills=%s, project_id=%s WHERE id=%s",
        (data["name"], data["email"], data["phone"], data["role"], data["skills"], data["project_id"], member_id),
    )
    conn.commit()
    conn.close()
    log_activity("Updated team member", data["name"])


def delete_team_member(member_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM team_members WHERE id=%s", (member_id,))
    conn.commit()
    conn.close()
    log_activity("Deleted team member", f"Member {member_id}")


def list_tasks():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        """
        SELECT t.*, u.name AS assignee_name, p.name AS project_name
        FROM tasks t
        LEFT JOIN users u ON t.assigned_to = u.id
        LEFT JOIN projects p ON t.project_id = p.id
        ORDER BY t.deadline, t.created_at DESC
        """
    )
    rows = cursor.fetchall()
    conn.close()
    return rows


def create_task(data):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO tasks (title, description, assigned_to, project_id, status, priority, deadline) VALUES (%s, %s, %s, %s, %s, %s, %s)",
        (data["title"], data["description"], data["assigned_to"], data["project_id"], data["status"], data["priority"], data["deadline"]),
    )
    conn.commit()
    conn.close()
    log_activity("Created task", data["title"])


def update_task(task_id, data):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE tasks SET title=%s, description=%s, assigned_to=%s, project_id=%s, status=%s, priority=%s, deadline=%s WHERE id=%s",
        (data["title"], data["description"], data["assigned_to"], data["project_id"], data["status"], data["priority"], data["deadline"], task_id),
    )
    conn.commit()
    conn.close()
    log_activity("Updated task", data["title"])


def delete_task(task_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM tasks WHERE id=%s", (task_id,))
    conn.commit()
    conn.close()
    log_activity("Deleted task", f"Task {task_id}")


def list_resources():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        """
        SELECT r.*, p.name AS project_name
        FROM resources r
        LEFT JOIN projects p ON r.project_id = p.id
        ORDER BY r.created_at DESC
        """
    )
    rows = cursor.fetchall()
    conn.close()
    return rows


def create_resource(data):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO resources (name, type, link, project_id) VALUES (%s, %s, %s, %s)",
        (data["name"], data["type"], data["link"], data["project_id"]),
    )
    conn.commit()
    conn.close()
    log_activity("Created resource", data["name"])


def update_resource(resource_id, data):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE resources SET name=%s, type=%s, link=%s, project_id=%s WHERE id=%s",
        (data["name"], data["type"], data["link"], data["project_id"], resource_id),
    )
    conn.commit()
    conn.close()
    log_activity("Updated resource", data["name"])


def delete_resource(resource_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM resources WHERE id=%s", (resource_id,))
    conn.commit()
    conn.close()
    log_activity("Deleted resource", f"Resource {resource_id}")


def get_profile_data():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM users ORDER BY id LIMIT 1")
    row = cursor.fetchone()
    conn.close()
    return row


def update_profile(user_id, data):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE users SET name=%s, email=%s, phone=%s, role=%s, skills=%s WHERE id=%s",
        (data["name"], data["email"], data["phone"], data["role"], data["skills"], user_id),
    )
    conn.commit()
    conn.close()
    log_activity("Updated profile", data["name"])


def change_password(user_id, password):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE users SET password=%s WHERE id=%s", (password, user_id))
    conn.commit()
    conn.close()
    log_activity("Changed password", f"User {user_id}")


def get_analytics_data():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT c.name, COUNT(p.id) AS count FROM categories c LEFT JOIN projects p ON p.category_id = c.id GROUP BY c.id")
    category_counts = cursor.fetchall()
    cursor.execute("SELECT status, COUNT(*) AS count FROM projects GROUP BY status")
    project_status_counts = cursor.fetchall()
    cursor.execute("SELECT status, COUNT(*) AS count FROM tasks GROUP BY status")
    task_status_counts = cursor.fetchall()
    cursor.execute("SELECT p.name, COUNT(tm.id) AS count FROM projects p LEFT JOIN team_members tm ON tm.project_id = p.id GROUP BY p.id")
    team_sizes = cursor.fetchall()
    conn.close()
    return category_counts, project_status_counts, task_status_counts, team_sizes
