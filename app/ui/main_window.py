import customtkinter as ctk
from app.config import APP_TITLE, APP_THEME
from app.database.repository import (
    create_project,
    create_resource,
    create_task,
    create_team_member,
    get_analytics_data,
    get_category_options,
    get_dashboard_stats,
    get_profile_data,
    get_project_details,
    get_project_options,
    get_recent_activity,
    get_user_options,
    list_projects,
    list_resources,
    list_tasks,
    list_team_members,
    update_profile,
)
from app.utils.nlp_parser import (
    detect_entity,
    parse_project_command,
    parse_resource_command,
    parse_task_command,
    parse_team_member_command,
)


class MainWindow(ctk.CTk):
    def __init__(self, database_ready=True):
        super().__init__()
        self.title(APP_TITLE)
        self.geometry("1400x900")
        self.minsize(1200, 800)
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        self.configure(fg_color=APP_THEME["bg"])

        self.sidebar = ctk.CTkFrame(self, width=280, corner_radius=0, fg_color=APP_THEME["sidebar"])
        self.sidebar.pack(side="left", fill="y")

        self.content = ctk.CTkScrollableFrame(
            self,
            corner_radius=0,
            fg_color=APP_THEME["bg"],
            scrollbar_button_color=APP_THEME["card"],
            scrollbar_button_hover_color=APP_THEME["accent"],
        )
        self.content.pack(side="right", fill="both", expand=True)

        self.database_ready = database_ready
        self.project_form_widgets = {}
        self.project_category_options = []
        self.project_user_options = []
        self.project_category_ids = {}
        self.project_user_ids = {}
        self.project_reference_options = []
        self.project_lookup = {}
        self.project_id_lookup = {}
        self.build_sidebar()
        self._load_project_reference_options()
        self.show_dashboard()

    def build_sidebar(self):
        title = ctk.CTkLabel(self.sidebar, text="Hackathon Workspace", font=ctk.CTkFont(size=22, weight="bold"), text_color=APP_THEME["text"])
        title.pack(padx=20, pady=(24, 8), anchor="w")

        subtitle = ctk.CTkLabel(self.sidebar, text="Plan. Collaborate. Build.", font=ctk.CTkFont(size=12), text_color=APP_THEME["muted"])
        subtitle.pack(padx=20, pady=(0, 12), anchor="w")

        status_color = APP_THEME["success"] if self.database_ready else APP_THEME["warning"]
        status_text = "Database Connected" if self.database_ready else "Database Offline"
        status_frame = ctk.CTkFrame(self.sidebar, corner_radius=12, fg_color=APP_THEME["card"])
        status_frame.pack(fill="x", padx=16, pady=(0, 18))
        ctk.CTkLabel(status_frame, text=status_text, font=ctk.CTkFont(size=12, weight="bold"), text_color=status_color).pack(side="left", padx=12, pady=10)

        modules = [
            ("Dashboard", self.show_dashboard),
            ("Projects", self.show_projects),
            ("Teams", self.show_teams),
            ("Tasks", self.show_tasks),
            ("Resources", self.show_resources),
            ("Analytics", self.show_analytics),
            ("Profile", self.show_profile),
        ]

        self.nav_buttons = []
        for text, command in modules:
            button = ctk.CTkButton(
                self.sidebar,
                text=text,
                command=command,
                height=38,
                corner_radius=10,
                fg_color="transparent",
                border_width=1,
                border_color=APP_THEME["card"],
                text_color=APP_THEME["text"],
            )
            button.pack(padx=16, pady=6, fill="x")
            self.nav_buttons.append(button)

        self.sidebar_bottom = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        self.sidebar_bottom.pack(side="bottom", fill="x", padx=16, pady=20)
        ctk.CTkLabel(self.sidebar_bottom, text="MySQL + CustomTkinter", font=ctk.CTkFont(size=11), text_color=APP_THEME["muted"]).pack(anchor="w")
        ctk.CTkLabel(self.sidebar_bottom, text="Version 1.0", font=ctk.CTkFont(size=11), text_color=APP_THEME["muted"]).pack(anchor="w", pady=(4,0))

    def clear_content(self):
        for widget in self.content.winfo_children():
            widget.destroy()
        # Reset the scroll position so the next section starts at the top
        # instead of opening where the previous section was scrolled to.
        canvas = getattr(self.content, "_parent_canvas", None)
        if canvas is not None:
            canvas.yview_moveto(0.0)

    def show_dashboard(self):
        self.clear_content()
        ctk.CTkLabel(self.content, text="Dashboard", font=ctk.CTkFont(size=24, weight="bold"), text_color=APP_THEME["text"]).pack(anchor="w", padx=24, pady=(24, 6))
        ctk.CTkLabel(self.content, text="Command center for your hackathon operations.", font=ctk.CTkFont(size=13), text_color=APP_THEME["muted"]).pack(anchor="w", padx=24, pady=(0, 20))

        if not self.database_ready:
            status = ctk.CTkFrame(self.content, corner_radius=14, fg_color=APP_THEME["card"])
            status.pack(fill="x", padx=24, pady=(0, 16))
            ctk.CTkLabel(status, text="MySQL connection unavailable", font=ctk.CTkFont(size=15, weight="bold"), text_color=APP_THEME["warning"]).pack(anchor="w", padx=16, pady=(12, 4))
            ctk.CTkLabel(status, text="Update the .env file with your local MySQL credentials to enable full database persistence.", font=ctk.CTkFont(size=12), text_color=APP_THEME["muted"]).pack(anchor="w", padx=16, pady=(0, 12))

        try:
            total_projects, active_projects, pending_tasks, upcoming_deadlines, total_team_members = get_dashboard_stats()
            activity_rows = get_recent_activity()
        except Exception:
            total_projects, active_projects, pending_tasks, upcoming_deadlines, total_team_members = 0, 0, 0, 0, 0
            activity_rows = []

        cards = ctk.CTkFrame(self.content, fg_color="transparent")
        cards.pack(fill="x", padx=24, pady=8)
        for title, value in [("Total Projects", str(total_projects)), ("Active Projects", str(active_projects)), ("Pending Tasks", str(pending_tasks)), ("Upcoming Deadlines", str(upcoming_deadlines))]:
            card = ctk.CTkFrame(cards, width=180, height=110, corner_radius=18, fg_color=APP_THEME["card"])
            card.pack(side="left", padx=8, pady=6)
            accent = ctk.CTkFrame(card, height=4, corner_radius=10, fg_color=APP_THEME["accent"])
            accent.pack(fill="x", padx=16, pady=(16, 8))
            ctk.CTkLabel(card, text=title, font=ctk.CTkFont(size=12), text_color=APP_THEME["muted"]).pack(anchor="w", padx=16)
            ctk.CTkLabel(card, text=value, font=ctk.CTkFont(size=28, weight="bold"), text_color=APP_THEME["text"]).pack(anchor="w", padx=16, pady=(4, 10))

        bottom = ctk.CTkFrame(self.content, corner_radius=18, fg_color=APP_THEME["card"])
        bottom.pack(fill="both", expand=True, padx=24, pady=18)
        ctk.CTkLabel(bottom, text="Recent Activity", font=ctk.CTkFont(size=18, weight="bold"), text_color=APP_THEME["text"]).pack(anchor="w", padx=20, pady=(20, 8))
        if activity_rows:
            for row in activity_rows:
                item = row.get("details") or row.get("action") or "Workspace activity"
                timestamp = str(row.get("created_at", ""))
                row_frame = ctk.CTkFrame(bottom, fg_color=APP_THEME["sidebar"], corner_radius=12)
                row_frame.pack(fill="x", padx=20, pady=6)
                ctk.CTkLabel(row_frame, text="•", width=16, font=ctk.CTkFont(size=14, weight="bold"), text_color=APP_THEME["accent"]).pack(side="left", padx=(12, 8), pady=12)
                body = ctk.CTkFrame(row_frame, fg_color="transparent")
                body.pack(side="left", fill="x", padx=(0, 12), pady=12)
                ctk.CTkLabel(body, text=f"{row.get('action', 'Activity')}: {item}", font=ctk.CTkFont(size=13), text_color=APP_THEME["muted"]).pack(anchor="w")
                if timestamp:
                    ctk.CTkLabel(body, text=timestamp, font=ctk.CTkFont(size=11), text_color=APP_THEME["muted"]).pack(anchor="w", pady=(2, 0))
        else:
            ctk.CTkLabel(bottom, text="No activity yet. Your workspace events will appear here.", font=ctk.CTkFont(size=13), text_color=APP_THEME["muted"]).pack(anchor="w", padx=20, pady=12)

    def _load_project_form_options(self):
        if not self.database_ready:
            return
        try:
            categories = get_category_options()
            users = get_user_options()
            self.project_category_options = [item["name"] for item in categories]
            self.project_user_options = [item["name"] for item in users]
            self.project_category_ids = {item["name"]: item["id"] for item in categories}
            self.project_user_ids = {item["name"]: item["id"] for item in users}
        except Exception:
            self.project_category_options = ["AI", "Health", "Fintech", "Sustainability", "Education"]
            self.project_user_options = ["Maya Chen"]
            self.project_category_ids = {"AI": 1, "Health": 1, "Fintech": 1, "Sustainability": 1, "Education": 1}
            self.project_user_ids = {"Maya Chen": 1}

    def _load_project_reference_options(self):
        try:
            projects = get_project_options()
        except Exception:
            projects = []

        self.project_reference_options = [item["name"] for item in projects]
        self.project_lookup = {item["name"]: item["id"] for item in projects}
        self.project_id_lookup = {str(item["id"]): item["id"] for item in projects}

    def _resolve_project_reference(self, value):
        if not value:
            return None

        text = str(value).strip()
        if not text:
            return None

        if text.isdigit():
            return self.project_id_lookup.get(text)

        if text in self.project_lookup:
            return self.project_lookup[text]

        for name, project_id in self.project_lookup.items():
            if text.lower() in name.lower():
                return project_id

        return None

    def _resolve_project_form_ids(self):
        selected_category = self.project_category_options[0] if self.project_category_options else "AI"
        selected_user = self.project_user_options[0] if self.project_user_options else "Maya Chen"
        category_id = self.project_category_ids.get(selected_category, 1)
        created_by = self.project_user_ids.get(selected_user, 1)
        return category_id, created_by

    def _resolve_user_reference(self, value):
        if not value:
            return None
        text = str(value).strip()
        if not text:
            return None
        if text in self.project_user_ids:
            return self.project_user_ids[text]
        for name, user_id in self.project_user_ids.items():
            if text.lower() == name.lower() or text.lower() in name.lower() or name.lower() in text.lower():
                return user_id
        return None

    def _add_nlp_card(self, example):
        card = ctk.CTkFrame(self.content, corner_radius=16, fg_color=APP_THEME["card"])
        card.pack(fill="x", padx=24, pady=(0, 16))
        header = ctk.CTkFrame(card, fg_color="transparent")
        header.pack(fill="x", padx=16, pady=(14, 2))
        ctk.CTkLabel(
            header,
            text="⚡ Quick Add via Natural Language",
            font=ctk.CTkFont(size=15, weight="bold"),
            text_color=APP_THEME["accent"],
        ).pack(side="left")
        ctk.CTkLabel(
            card,
            text=f"Example: {example}",
            font=ctk.CTkFont(size=12),
            text_color=APP_THEME["muted"],
            justify="left",
            wraplength=1080,
        ).pack(anchor="w", padx=16, pady=(2, 8))
        self.nl_entry = ctk.CTkEntry(card, placeholder_text="Type your sentence in English and click 'Parse & Create'")
        self.nl_entry.pack(fill="x", padx=16, pady=(0, 8))
        actions = ctk.CTkFrame(card, fg_color="transparent")
        actions.pack(fill="x", padx=16, pady=(0, 14))
        ctk.CTkButton(
            actions,
            text="Parse & Create",
            fg_color=APP_THEME["accent"],
            command=self._handle_nlp_submit,
        ).pack(side="left")
        self.nl_status_label = ctk.CTkLabel(
            actions,
            text="",
            font=ctk.CTkFont(size=12),
            text_color=APP_THEME["muted"],
            wraplength=980,
            justify="left",
        )
        self.nl_status_label.pack(side="left", padx=12)

    def _handle_nlp_submit(self):
        if not self.database_ready:
            self.nl_status_label.configure(text="Database unavailable. Configure MySQL first.")
            return

        sentence = self.nl_entry.get().strip()
        if not sentence:
            self.nl_status_label.configure(
                text="Type a sentence first, e.g. 'Create a task titled Fix bug for project X, deadline 2026-08-01'."
            )
            return

        kind = detect_entity(sentence)
        try:
            if kind == "project":
                payload, warnings, _ = parse_project_command(sentence)
                self._submit_project_nlp(payload, warnings)
            elif kind == "team":
                payload, warnings, _ = parse_team_member_command(sentence)
                self._submit_team_member_nlp(payload, warnings)
            elif kind == "task":
                payload, warnings, _ = parse_task_command(sentence)
                self._submit_task_nlp(payload, warnings)
            elif kind == "resource":
                payload, warnings, _ = parse_resource_command(sentence)
                self._submit_resource_nlp(payload, warnings)
            else:
                self.nl_status_label.configure(
                    text="Start your sentence with 'project', 'team member', 'task' or 'resource', e.g. "
                         "'Create a project named X, category AI, deadline 2026-09-01'."
                )
        except Exception as exc:
            self.nl_status_label.configure(text=f"Unable to parse sentence: {exc}")

    def _submit_project_nlp(self, payload, warnings):
        if not payload.get("name"):
            self.nl_status_label.configure(
                text="Could not detect the project name. Use e.g. 'Create a project named Smart Campus App, "
                     "category AI, technology stack Python, deadline 2026-09-01'."
            )
            return

        category_id, created_by = self._resolve_project_form_ids()
        if payload.get("category"):
            for name, cid in self.project_category_ids.items():
                if payload["category"].lower() in name.lower() or name.lower() in payload["category"].lower():
                    category_id = cid
                    break
        if payload.get("created_by_name"):
            resolved = self._resolve_user_reference(payload["created_by_name"])
            if resolved:
                created_by = resolved

        payload["category_id"] = category_id
        payload["created_by"] = created_by
        try:
            create_project(payload)
            detail = f"Project '{payload['name']}' created successfully."
            if warnings:
                detail += "  |  " + " ".join(warnings)
            self.nl_status_label.configure(text=detail)
            self._render_project_list()
        except Exception as exc:
            self.nl_status_label.configure(text=f"Unable to create project: {exc}")

    def _submit_team_member_nlp(self, payload, warnings):
        if not payload.get("name") or not payload.get("email"):
            self.nl_status_label.configure(
                text="Name and email are required. Use e.g. 'Add a team member named Priya Shah, "
                     "email priya@hackathon.com, role Designer, skills Figma'."
            )
            return

        if payload.get("project"):
            project_id = self._resolve_project_reference(payload["project"])
            if project_id is None:
                self.nl_status_label.configure(
                    text=f"Project '{payload['project']}' not found. Enter a valid project name or ID."
                )
                return
            payload["project_id"] = project_id

        try:
            create_team_member(payload)
            detail = f"Team member '{payload['name']}' ({payload['email']}) added."
            if warnings:
                detail += "  |  " + " ".join(warnings)
            self.show_teams()
            self.nl_status_label.configure(text=detail)
        except Exception as exc:
            self.nl_status_label.configure(text=f"Unable to add team member: {exc}")

    def _submit_task_nlp(self, payload, warnings):
        if not payload.get("title"):
            self.nl_status_label.configure(
                text="Could not detect the task title. Use e.g. 'Create a task titled Fix login bug "
                     "for project Smart Campus App, deadline 2026-08-01, priority High'."
            )
            return

        project_id = None
        if payload.get("project"):
            project_id = self._resolve_project_reference(payload["project"])
            if project_id is None:
                self.nl_status_label.configure(
                    text=f"Project '{payload['project']}' not found. Enter a valid project name or ID."
                )
                return

        assigned_to = None
        if payload.get("assigned_to"):
            assigned_to = self._resolve_user_reference(payload["assigned_to"])

        task_payload = {
            "title": payload.get("title", ""),
            "description": payload.get("description", ""),
            "assigned_to": assigned_to,
            "project_id": project_id,
            "status": payload.get("status", "Pending"),
            "priority": payload.get("priority", "Medium"),
            "deadline": payload.get("deadline"),
        }
        try:
            create_task(task_payload)
            detail = f"Task '{task_payload['title']}' created."
            if warnings:
                detail += "  |  " + " ".join(warnings)
            self.show_tasks()
            self.nl_status_label.configure(text=detail)
        except Exception as exc:
            self.nl_status_label.configure(text=f"Unable to create task: {exc}")

    def _submit_resource_nlp(self, payload, warnings):
        if not payload.get("name"):
            self.nl_status_label.configure(
                text="Could not detect the resource name. Use e.g. 'Add a resource named Design System "
                     "of type Design, link https://..., for project Smart Campus App'."
            )
            return

        project_id = None
        if payload.get("project"):
            project_id = self._resolve_project_reference(payload["project"])
            if project_id is None:
                self.nl_status_label.configure(
                    text=f"Project '{payload['project']}' not found. Enter a valid project name or ID."
                )
                return

        resource_payload = {
            "name": payload.get("name", ""),
            "type": payload.get("type", "Link") or "Link",
            "link": payload.get("link", ""),
            "project_id": project_id,
        }
        try:
            create_resource(resource_payload)
            detail = f"Resource '{resource_payload['name']}' added."
            if warnings:
                detail += "  |  " + " ".join(warnings)
            self.show_resources()
            self.nl_status_label.configure(text=detail)
        except Exception as exc:
            self.nl_status_label.configure(text=f"Unable to add resource: {exc}")
    def _submit_project(self):
        if not self.database_ready:
            self.project_status_label.configure(text="Database unavailable. Configure MySQL first.")
            return

        category_id, created_by = self._resolve_project_form_ids()

        payload = {
            "name": self.project_name_entry.get().strip(),
            "problem_statement": self.project_problem_entry.get("1.0", "end").strip(),
            "category_id": category_id,
            "technology_stack": self.project_stack_entry.get().strip(),
            "github_link": self.project_github_entry.get().strip(),
            "start_date": self.project_start_entry.get().strip(),
            "deadline": self.project_deadline_entry.get().strip(),
            "status": self.project_status_var.get(),
            "priority": self.project_priority_var.get(),
            "created_by": created_by,
        }
        if not payload["name"] or not payload["problem_statement"]:
            self.project_status_label.configure(text="Project name and problem statement are required.")
            return

        try:
            create_project(payload)
            self.project_status_label.configure(text="Project created successfully.")
            self.project_name_entry.delete(0, "end")
            self.project_problem_entry.delete("1.0", "end")
            self.project_stack_entry.delete(0, "end")
            self.project_github_entry.delete(0, "end")
            self.project_start_entry.delete(0, "end")
            self.project_deadline_entry.delete(0, "end")
            self._render_project_list()
        except Exception as exc:
            self.project_status_label.configure(text=f"Unable to create project: {exc}")

    def _render_project_list(self):
        if self.project_list_frame is not None:
            for widget in self.project_list_frame.winfo_children():
                widget.destroy()

        if not self.database_ready:
            ctk.CTkLabel(self.project_list_frame, text="Connect to MySQL to load and manage project records.", font=ctk.CTkFont(size=13), text_color=APP_THEME["muted"]).pack(anchor="w")
            return

        try:
            projects = list_projects()
        except Exception as exc:
            ctk.CTkLabel(self.project_list_frame, text=f"Unable to load projects: {exc}", font=ctk.CTkFont(size=13), text_color=APP_THEME["muted"]).pack(anchor="w")
            return

        if not projects:
            ctk.CTkLabel(self.project_list_frame, text="No projects yet. Create your first project.", font=ctk.CTkFont(size=14), text_color=APP_THEME["muted"]).pack(anchor="w", pady=12)
            return

        for item in projects:
            card = ctk.CTkFrame(self.project_list_frame, corner_radius=14, fg_color=APP_THEME["card"])
            card.pack(fill="x", pady=8)
            ctk.CTkLabel(card, text=item["name"], font=ctk.CTkFont(size=16, weight="bold"), text_color=APP_THEME["text"]).pack(anchor="w", padx=14, pady=(10, 4))
            ctk.CTkLabel(card, text=item.get("problem_statement", ""), font=ctk.CTkFont(size=12), text_color=APP_THEME["muted"]).pack(anchor="w", padx=14, pady=(0, 8))
            ctk.CTkLabel(card, text=f"Status: {item.get('status', 'Planning')} • Priority: {item.get('priority', 'Medium')} • Deadline: {item.get('deadline') or 'TBD'}", font=ctk.CTkFont(size=12), text_color=APP_THEME["muted"]).pack(anchor="w", padx=14, pady=(0, 10))

    def _submit_team_member(self):
        if not self.database_ready:
            self.team_status_label.configure(text="Database unavailable. Configure MySQL first.")
            return

        project_ref = self.team_project_entry.get().strip()
        project_id = self._resolve_project_reference(project_ref) if project_ref else None
        if project_ref and project_id is None:
            self.team_status_label.configure(text="Project not found. Enter a valid project name or ID.")
            return

        payload = {
            "name": self.team_name_entry.get().strip(),
            "email": self.team_email_entry.get().strip(),
            "phone": self.team_phone_entry.get().strip(),
            "role": self.team_role_entry.get().strip() or "Member",
            "skills": self.team_skills_entry.get().strip(),
            "project_id": project_id,
        }
        if payload["name"] and payload["email"]:
            try:
                create_team_member(payload)
                self.team_status_label.configure(text="Team member added successfully.")
                self.show_teams()
            except Exception as exc:
                self.team_status_label.configure(text=f"Unable to add team member: {exc}")
        else:
            self.team_status_label.configure(text="Name and email are required.")

    def _submit_task(self):
        if not self.database_ready:
            self.task_status_label.configure(text="Database unavailable. Configure MySQL first.")
            return

        project_ref = self.task_project_entry.get().strip()
        project_id = self._resolve_project_reference(project_ref) if project_ref else None
        if project_ref and project_id is None:
            self.task_status_label.configure(text="Project not found. Enter a valid project name or ID.")
            return

        payload = {
            "title": self.task_title_entry.get().strip(),
            "description": self.task_description_entry.get("1.0", "end").strip(),
            "assigned_to": None,
            "project_id": project_id,
            "status": self.task_status_var.get(),
            "priority": self.task_priority_var.get(),
            "deadline": self.task_deadline_entry.get().strip(),
        }
        if not payload["title"]:
            self.task_status_label.configure(text="Task title is required.")
            return

        try:
            create_task(payload)
            self.task_status_label.configure(text="Task added successfully.")
            self.show_tasks()
        except Exception as exc:
            self.task_status_label.configure(text=f"Unable to add task: {exc}")

    def _submit_resource(self):
        if not self.database_ready:
            self.resource_status_label.configure(text="Database unavailable. Configure MySQL first.")
            return

        project_ref = self.resource_project_entry.get().strip()
        project_id = self._resolve_project_reference(project_ref) if project_ref else None
        if project_ref and project_id is None:
            self.resource_status_label.configure(text="Project not found. Enter a valid project name or ID.")
            return

        payload = {
            "name": self.resource_name_entry.get().strip(),
            "type": self.resource_type_entry.get().strip() or "Link",
            "link": self.resource_link_entry.get().strip(),
            "project_id": project_id,
        }
        if not payload["name"]:
            self.resource_status_label.configure(text="Resource name is required.")
            return

        try:
            create_resource(payload)
            self.resource_status_label.configure(text="Resource added successfully.")
            self.show_resources()
        except Exception as exc:
            self.resource_status_label.configure(text=f"Unable to add resource: {exc}")

    def show_projects(self):
        self.clear_content()
        ctk.CTkLabel(self.content, text="Projects", font=ctk.CTkFont(size=24, weight="bold"), text_color=APP_THEME["text"]).pack(anchor="w", padx=24, pady=(24, 6))
        ctk.CTkLabel(self.content, text="Manage hackathon initiatives with a polished project workspace.", font=ctk.CTkFont(size=13), text_color=APP_THEME["muted"]).pack(anchor="w", padx=24, pady=(0, 16))

        self._add_nlp_card(
            "Create a project called Smart Campus App to automate parking allocation, category AI, "
            "technology stack Python and OpenCV, deadline 2026-09-01, status Active, priority High"
        )

        form = ctk.CTkFrame(self.content, corner_radius=16, fg_color=APP_THEME["card"])
        form.pack(fill="x", padx=24, pady=(0, 16))

        self.project_name_entry = ctk.CTkEntry(form, placeholder_text="Project name")
        self.project_name_entry.pack(fill="x", padx=16, pady=(16, 8))

        self.project_problem_entry = ctk.CTkTextbox(form, height=90)
        self.project_problem_entry.pack(fill="x", padx=16, pady=(0, 8))

        grid = ctk.CTkFrame(form, fg_color="transparent")
        grid.pack(fill="x", padx=16, pady=(0, 8))

        self.project_stack_entry = ctk.CTkEntry(grid, placeholder_text="Technology stack")
        self.project_stack_entry.grid(row=0, column=0, padx=(0, 8), pady=4, sticky="ew")
        self.project_github_entry = ctk.CTkEntry(grid, placeholder_text="GitHub link")
        self.project_github_entry.grid(row=0, column=1, padx=(0, 8), pady=4, sticky="ew")
        self.project_start_entry = ctk.CTkEntry(grid, placeholder_text="Start date (YYYY-MM-DD)")
        self.project_start_entry.grid(row=1, column=0, padx=(0, 8), pady=4, sticky="ew")
        self.project_deadline_entry = ctk.CTkEntry(grid, placeholder_text="Deadline (YYYY-MM-DD)")
        self.project_deadline_entry.grid(row=1, column=1, padx=(0, 8), pady=4, sticky="ew")
        grid.grid_columnconfigure(0, weight=1)
        grid.grid_columnconfigure(1, weight=1)

        self.project_status_var = ctk.StringVar(value="Planning")
        self.project_priority_var = ctk.StringVar(value="Medium")
        self.project_status_var.set("Planning")
        self.project_priority_var.set("Medium")

        status_menu = ctk.CTkOptionMenu(form, variable=self.project_status_var, values=["Planning", "Active", "Pending", "Completed"])
        status_menu.pack(anchor="w", padx=16, pady=4)
        priority_menu = ctk.CTkOptionMenu(form, variable=self.project_priority_var, values=["Low", "Medium", "High"])
        priority_menu.pack(anchor="w", padx=16, pady=4)

        actions = ctk.CTkFrame(form, fg_color="transparent")
        actions.pack(fill="x", padx=16, pady=(8, 16))
        ctk.CTkButton(actions, text="Create Project", fg_color=APP_THEME["accent"], command=self._submit_project).pack(side="left")
        self.project_status_label = ctk.CTkLabel(actions, text="", font=ctk.CTkFont(size=12), text_color=APP_THEME["muted"])
        self.project_status_label.pack(side="left", padx=12)

        self.project_list_frame = ctk.CTkFrame(self.content, corner_radius=16, fg_color="transparent")
        self.project_list_frame.pack(fill="both", expand=True, padx=24, pady=(0, 8))

        self._load_project_form_options()
        self._render_project_list()

    def show_teams(self):
        self.clear_content()
        ctk.CTkLabel(self.content, text="Teams", font=ctk.CTkFont(size=24, weight="bold"), text_color=APP_THEME["text"]).pack(anchor="w", padx=24, pady=(24, 6))
        ctk.CTkLabel(self.content, text="Coordinate your team structure and ownership.", font=ctk.CTkFont(size=13), text_color=APP_THEME["muted"]).pack(anchor="w", padx=24, pady=(0, 16))
        self._load_project_reference_options()
        self._load_project_form_options()
        self._add_nlp_card(
            "Add a team member named Priya Shah, email priya@hackathon.com, phone +1-555-2222, "
            "role Designer, skills Figma, for project Accessible AI Assistant"
        )

        form = ctk.CTkFrame(self.content, corner_radius=16, fg_color=APP_THEME["card"])
        form.pack(fill="x", padx=24, pady=(0, 16))

        self.team_name_entry = ctk.CTkEntry(form, placeholder_text="Full name")
        self.team_name_entry.pack(fill="x", padx=16, pady=(16, 8))
        self.team_email_entry = ctk.CTkEntry(form, placeholder_text="Email")
        self.team_email_entry.pack(fill="x", padx=16, pady=4)
        self.team_phone_entry = ctk.CTkEntry(form, placeholder_text="Phone")
        self.team_phone_entry.pack(fill="x", padx=16, pady=4)
        self.team_role_entry = ctk.CTkEntry(form, placeholder_text="Role")
        self.team_role_entry.pack(fill="x", padx=16, pady=4)
        self.team_skills_entry = ctk.CTkEntry(form, placeholder_text="Skills")
        self.team_skills_entry.pack(fill="x", padx=16, pady=4)
        self.team_project_entry = ctk.CTkEntry(form, placeholder_text="Project (name or ID)")
        self.team_project_entry.pack(fill="x", padx=16, pady=4)

        actions = ctk.CTkFrame(form, fg_color="transparent")
        actions.pack(fill="x", padx=16, pady=(8, 16))
        ctk.CTkButton(actions, text="Add Member", fg_color=APP_THEME["accent"], command=self._submit_team_member).pack(side="left")
        self.team_status_label = ctk.CTkLabel(actions, text="", font=ctk.CTkFont(size=12), text_color=APP_THEME["muted"])
        self.team_status_label.pack(side="left", padx=12)

        try:
            members = list_team_members()
        except Exception:
            members = []

        if not members:
            ctk.CTkLabel(self.content, text="No team members yet. Invite collaborators.", font=ctk.CTkFont(size=14), text_color=APP_THEME["muted"]).pack(anchor="w", padx=24, pady=20)
            return

        for member in members:
            card = ctk.CTkFrame(self.content, corner_radius=14, fg_color=APP_THEME["card"])
            card.pack(fill="x", padx=24, pady=8)
            ctk.CTkLabel(card, text=member.get("name", "Team member"), font=ctk.CTkFont(size=16, weight="bold"), text_color=APP_THEME["text"]).pack(anchor="w", padx=14, pady=(10, 2))
            ctk.CTkLabel(card, text=f"{member.get('role', 'Member')} • {member.get('email', 'No email')}", font=ctk.CTkFont(size=12), text_color=APP_THEME["muted"]).pack(anchor="w", padx=14, pady=(0, 2))
            if member.get("project_name"):
                ctk.CTkLabel(card, text=f"Project: {member.get('project_name')}", font=ctk.CTkFont(size=12), text_color=APP_THEME["muted"]).pack(anchor="w", padx=14, pady=(0, 10))

    def show_tasks(self):
        self.clear_content()
        ctk.CTkLabel(self.content, text="Tasks", font=ctk.CTkFont(size=24, weight="bold"), text_color=APP_THEME["text"]).pack(anchor="w", padx=24, pady=(24, 6))
        ctk.CTkLabel(self.content, text="Track delivery progress and deadlines.", font=ctk.CTkFont(size=13), text_color=APP_THEME["muted"]).pack(anchor="w", padx=24, pady=(0, 16))
        self._load_project_reference_options()
        self._load_project_form_options()
        self._add_nlp_card(
            "Create a task titled Finalize onboarding flow assigned to Maya Chen for project "
            "Accessible AI Assistant, deadline 2026-08-20, priority High, status In Progress"
        )

        form = ctk.CTkFrame(self.content, corner_radius=16, fg_color=APP_THEME["card"])
        form.pack(fill="x", padx=24, pady=(0, 16))

        self.task_title_entry = ctk.CTkEntry(form, placeholder_text="Task title")
        self.task_title_entry.pack(fill="x", padx=16, pady=(16, 8))
        self.task_description_entry = ctk.CTkTextbox(form, height=90)
        self.task_description_entry.pack(fill="x", padx=16, pady=4)
        self.task_deadline_entry = ctk.CTkEntry(form, placeholder_text="Deadline (YYYY-MM-DD)")
        self.task_deadline_entry.pack(fill="x", padx=16, pady=4)
        self.task_project_entry = ctk.CTkEntry(form, placeholder_text="Project (name or ID)")
        self.task_project_entry.pack(fill="x", padx=16, pady=4)

        self.task_status_var = ctk.StringVar(value="Pending")
        self.task_priority_var = ctk.StringVar(value="Medium")
        status_menu = ctk.CTkOptionMenu(form, variable=self.task_status_var, values=["Pending", "In Progress", "Completed"])
        status_menu.pack(anchor="w", padx=16, pady=4)
        priority_menu = ctk.CTkOptionMenu(form, variable=self.task_priority_var, values=["Low", "Medium", "High"])
        priority_menu.pack(anchor="w", padx=16, pady=4)

        actions = ctk.CTkFrame(form, fg_color="transparent")
        actions.pack(fill="x", padx=16, pady=(8, 16))
        ctk.CTkButton(actions, text="Add Task", fg_color=APP_THEME["accent"], command=self._submit_task).pack(side="left")
        self.task_status_label = ctk.CTkLabel(actions, text="", font=ctk.CTkFont(size=12), text_color=APP_THEME["muted"])
        self.task_status_label.pack(side="left", padx=12)

        try:
            tasks = list_tasks()
        except Exception:
            tasks = []

        if not tasks:
            ctk.CTkLabel(self.content, text="No tasks yet. Create your first sprint task.", font=ctk.CTkFont(size=14), text_color=APP_THEME["muted"]).pack(anchor="w", padx=24, pady=20)
            return

        for task in tasks:
            card = ctk.CTkFrame(self.content, corner_radius=14, fg_color=APP_THEME["card"])
            card.pack(fill="x", padx=24, pady=8)
            ctk.CTkLabel(card, text=task.get("title", "Task"), font=ctk.CTkFont(size=16, weight="bold"), text_color=APP_THEME["text"]).pack(anchor="w", padx=14, pady=(10, 2))
            ctk.CTkLabel(card, text=task.get("description") or "No description provided", font=ctk.CTkFont(size=12), text_color=APP_THEME["muted"]).pack(anchor="w", padx=14, pady=(0, 6))
            ctk.CTkLabel(card, text=f"Status: {task.get('status', 'Pending')} • Priority: {task.get('priority', 'Medium')} • Deadline: {task.get('deadline') or 'TBD'}", font=ctk.CTkFont(size=12), text_color=APP_THEME["muted"]).pack(anchor="w", padx=14, pady=(0, 10))

    def show_resources(self):
        self.clear_content()
        ctk.CTkLabel(self.content, text="Resources", font=ctk.CTkFont(size=24, weight="bold"), text_color=APP_THEME["text"]).pack(anchor="w", padx=24, pady=(24, 6))
        ctk.CTkLabel(self.content, text="Keep essential links and assets within reach.", font=ctk.CTkFont(size=13), text_color=APP_THEME["muted"]).pack(anchor="w", padx=24, pady=(0, 16))
        self._load_project_reference_options()
        self._load_project_form_options()
        self._add_nlp_card(
            "Add a resource named Figma Design System of type Design, "
            "link https://figma.com/design, for project Smart Campus App"
        )

        form = ctk.CTkFrame(self.content, corner_radius=16, fg_color=APP_THEME["card"])
        form.pack(fill="x", padx=24, pady=(0, 16))

        self.resource_name_entry = ctk.CTkEntry(form, placeholder_text="Resource name")
        self.resource_name_entry.pack(fill="x", padx=16, pady=(16, 8))
        self.resource_type_entry = ctk.CTkEntry(form, placeholder_text="Type")
        self.resource_type_entry.pack(fill="x", padx=16, pady=4)
        self.resource_link_entry = ctk.CTkEntry(form, placeholder_text="Link")
        self.resource_link_entry.pack(fill="x", padx=16, pady=4)
        self.resource_project_entry = ctk.CTkEntry(form, placeholder_text="Project (name or ID)")
        self.resource_project_entry.pack(fill="x", padx=16, pady=4)

        actions = ctk.CTkFrame(form, fg_color="transparent")
        actions.pack(fill="x", padx=16, pady=(8, 16))
        ctk.CTkButton(actions, text="Add Resource", fg_color=APP_THEME["accent"], command=self._submit_resource).pack(side="left")
        self.resource_status_label = ctk.CTkLabel(actions, text="", font=ctk.CTkFont(size=12), text_color=APP_THEME["muted"])
        self.resource_status_label.pack(side="left", padx=12)

        try:
            resources = list_resources()
        except Exception:
            resources = []

        if not resources:
            ctk.CTkLabel(self.content, text="No resources shared yet.", font=ctk.CTkFont(size=14), text_color=APP_THEME["muted"]).pack(anchor="w", padx=24, pady=20)
            return

        for resource in resources:
            card = ctk.CTkFrame(self.content, corner_radius=14, fg_color=APP_THEME["card"])
            card.pack(fill="x", padx=24, pady=8)
            ctk.CTkLabel(card, text=resource.get("name", "Resource"), font=ctk.CTkFont(size=16, weight="bold"), text_color=APP_THEME["text"]).pack(anchor="w", padx=14, pady=(10, 2))
            ctk.CTkLabel(card, text=f"Type: {resource.get('type', 'Link')} • Project: {resource.get('project_name') or 'General'}", font=ctk.CTkFont(size=12), text_color=APP_THEME["muted"]).pack(anchor="w", padx=14, pady=(0, 6))
            if resource.get("link"):
                ctk.CTkLabel(card, text=resource.get("link"), font=ctk.CTkFont(size=12), text_color=APP_THEME["accent"]).pack(anchor="w", padx=14, pady=(0, 10))

    def _load_project_details(self):
        query = self.analytics_query_entry.get().strip()
        if not query:
            self.analytics_status_label.configure(text="Enter a project name or ID to inspect it.")
            return

        try:
            details = get_project_details(query)
        except Exception as exc:
            self.analytics_status_label.configure(text=f"Unable to load project details: {exc}")
            return

        for widget in self.analytics_result_frame.winfo_children():
            widget.destroy()

        if not details:
            self.analytics_status_label.configure(text="No matching project found.")
            return

        project = details["project"]
        self.analytics_status_label.configure(text=f"Showing details for {project.get('name', 'project')}")

        card = ctk.CTkFrame(self.analytics_result_frame, corner_radius=14, fg_color=APP_THEME["card"])
        card.pack(fill="x", pady=8)
        ctk.CTkLabel(card, text=project.get("name", "Project"), font=ctk.CTkFont(size=18, weight="bold"), text_color=APP_THEME["text"]).pack(anchor="w", padx=14, pady=(10, 4))
        ctk.CTkLabel(card, text=project.get("problem_statement", ""), font=ctk.CTkFont(size=12), text_color=APP_THEME["muted"]).pack(anchor="w", padx=14, pady=(0, 8))
        ctk.CTkLabel(card, text=f"Category: {project.get('category_name') or 'Uncategorized'} • Status: {project.get('status', 'Planning')} • Priority: {project.get('priority', 'Medium')}", font=ctk.CTkFont(size=12), text_color=APP_THEME["muted"]).pack(anchor="w", padx=14, pady=(0, 4))
        ctk.CTkLabel(card, text=f"Owner: {project.get('owner_name') or 'Unassigned'} • Start: {project.get('start_date') or 'TBD'} • Deadline: {project.get('deadline') or 'TBD'}", font=ctk.CTkFont(size=12), text_color=APP_THEME["muted"]).pack(anchor="w", padx=14, pady=(0, 4))
        if project.get("github_link"):
            ctk.CTkLabel(card, text=f"GitHub: {project.get('github_link')}", font=ctk.CTkFont(size=12), text_color=APP_THEME["accent"]).pack(anchor="w", padx=14, pady=(0, 10))

        if details["tasks"]:
            task_card = ctk.CTkFrame(self.analytics_result_frame, corner_radius=14, fg_color=APP_THEME["card"])
            task_card.pack(fill="x", pady=8)
            ctk.CTkLabel(task_card, text="Tasks", font=ctk.CTkFont(size=16, weight="bold"), text_color=APP_THEME["text"]).pack(anchor="w", padx=14, pady=(10, 6))
            for task in details["tasks"]:
                ctk.CTkLabel(task_card, text=f"• {task.get('title', 'Task')} ({task.get('status', 'Pending')})", font=ctk.CTkFont(size=12), text_color=APP_THEME["muted"]).pack(anchor="w", padx=16, pady=2)

        if details["team_members"]:
            team_card = ctk.CTkFrame(self.analytics_result_frame, corner_radius=14, fg_color=APP_THEME["card"])
            team_card.pack(fill="x", pady=8)
            ctk.CTkLabel(team_card, text="Team members", font=ctk.CTkFont(size=16, weight="bold"), text_color=APP_THEME["text"]).pack(anchor="w", padx=14, pady=(10, 6))
            for member in details["team_members"]:
                ctk.CTkLabel(team_card, text=f"• {member.get('name', 'Member')} — {member.get('role', 'Member')}", font=ctk.CTkFont(size=12), text_color=APP_THEME["muted"]).pack(anchor="w", padx=16, pady=2)

        if details["resources"]:
            resource_card = ctk.CTkFrame(self.analytics_result_frame, corner_radius=14, fg_color=APP_THEME["card"])
            resource_card.pack(fill="x", pady=8)
            ctk.CTkLabel(resource_card, text="Resources", font=ctk.CTkFont(size=16, weight="bold"), text_color=APP_THEME["text"]).pack(anchor="w", padx=14, pady=(10, 6))
            for resource in details["resources"]:
                ctk.CTkLabel(resource_card, text=f"• {resource.get('name', 'Resource')} ({resource.get('type', 'Link')})", font=ctk.CTkFont(size=12), text_color=APP_THEME["muted"]).pack(anchor="w", padx=16, pady=2)

    def show_analytics(self):
        self.clear_content()
        ctk.CTkLabel(self.content, text="Analytics", font=ctk.CTkFont(size=24, weight="bold"), text_color=APP_THEME["text"]).pack(anchor="w", padx=24, pady=(24, 6))
        ctk.CTkLabel(self.content, text="Inspect project details and workspace momentum.", font=ctk.CTkFont(size=13), text_color=APP_THEME["muted"]).pack(anchor="w", padx=24, pady=(0, 16))

        search_frame = ctk.CTkFrame(self.content, corner_radius=16, fg_color=APP_THEME["card"])
        search_frame.pack(fill="x", padx=24, pady=(0, 12))
        self.analytics_query_entry = ctk.CTkEntry(search_frame, placeholder_text="Enter project name or ID")
        self.analytics_query_entry.pack(fill="x", padx=16, pady=(16, 8))
        actions = ctk.CTkFrame(search_frame, fg_color="transparent")
        actions.pack(fill="x", padx=16, pady=(0, 16))
        ctk.CTkButton(actions, text="Inspect Project", fg_color=APP_THEME["accent"], command=self._load_project_details).pack(side="left")
        self.analytics_status_label = ctk.CTkLabel(actions, text="", font=ctk.CTkFont(size=12), text_color=APP_THEME["muted"])
        self.analytics_status_label.pack(side="left", padx=12)

        self.analytics_result_frame = ctk.CTkFrame(self.content, corner_radius=16, fg_color="transparent")
        self.analytics_result_frame.pack(fill="both", expand=True, padx=24, pady=(0, 8))

        try:
            total_projects, active_projects, pending_tasks, upcoming_deadlines, _ = get_dashboard_stats()
            category_counts, project_status_counts, task_status_counts, team_sizes = get_analytics_data()
        except Exception:
            total_projects, active_projects, pending_tasks, upcoming_deadlines = 0, 0, 0, 0
            category_counts, project_status_counts, task_status_counts, team_sizes = [], [], [], []

        summary = [
            ("Projects", total_projects),
            ("Active", active_projects),
            ("Pending Tasks", pending_tasks),
            ("Upcoming Deadlines", upcoming_deadlines),
        ]

        for title, value in summary:
            card = ctk.CTkFrame(self.content, corner_radius=14, fg_color=APP_THEME["card"])
            card.pack(fill="x", padx=24, pady=8)
            ctk.CTkLabel(card, text=title, font=ctk.CTkFont(size=12), text_color=APP_THEME["muted"]).pack(anchor="w", padx=14, pady=(10, 2))
            ctk.CTkLabel(card, text=str(value), font=ctk.CTkFont(size=24, weight="bold"), text_color=APP_THEME["text"]).pack(anchor="w", padx=14, pady=(0, 10))

        if category_counts:
            category_card = ctk.CTkFrame(self.content, corner_radius=14, fg_color=APP_THEME["card"])
            category_card.pack(fill="x", padx=24, pady=8)
            ctk.CTkLabel(category_card, text="Project categories", font=ctk.CTkFont(size=16, weight="bold"), text_color=APP_THEME["text"]).pack(anchor="w", padx=14, pady=(10, 6))
            for item in category_counts:
                ctk.CTkLabel(category_card, text=f"• {item.get('name', 'Untitled')}: {item.get('count', 0)}", font=ctk.CTkFont(size=12), text_color=APP_THEME["muted"]).pack(anchor="w", padx=16, pady=2)

        if project_status_counts:
            status_card = ctk.CTkFrame(self.content, corner_radius=14, fg_color=APP_THEME["card"])
            status_card.pack(fill="x", padx=24, pady=8)
            ctk.CTkLabel(status_card, text="Project status", font=ctk.CTkFont(size=16, weight="bold"), text_color=APP_THEME["text"]).pack(anchor="w", padx=14, pady=(10, 6))
            for item in project_status_counts:
                ctk.CTkLabel(status_card, text=f"• {item.get('status', 'Unknown')}: {item.get('count', 0)}", font=ctk.CTkFont(size=12), text_color=APP_THEME["muted"]).pack(anchor="w", padx=16, pady=2)

        if task_status_counts:
            task_card = ctk.CTkFrame(self.content, corner_radius=14, fg_color=APP_THEME["card"])
            task_card.pack(fill="x", padx=24, pady=8)
            ctk.CTkLabel(task_card, text="Task status", font=ctk.CTkFont(size=16, weight="bold"), text_color=APP_THEME["text"]).pack(anchor="w", padx=14, pady=(10, 6))
            for item in task_status_counts:
                ctk.CTkLabel(task_card, text=f"• {item.get('status', 'Unknown')}: {item.get('count', 0)}", font=ctk.CTkFont(size=12), text_color=APP_THEME["muted"]).pack(anchor="w", padx=16, pady=2)

        if team_sizes:
            team_card = ctk.CTkFrame(self.content, corner_radius=14, fg_color=APP_THEME["card"])
            team_card.pack(fill="x", padx=24, pady=8)
            ctk.CTkLabel(team_card, text="Team distribution", font=ctk.CTkFont(size=16, weight="bold"), text_color=APP_THEME["text"]).pack(anchor="w", padx=14, pady=(10, 6))
            for item in team_sizes:
                ctk.CTkLabel(team_card, text=f"• {item.get('name', 'Project')}: {item.get('count', 0)} member(s)", font=ctk.CTkFont(size=12), text_color=APP_THEME["muted"]).pack(anchor="w", padx=16, pady=2)

    def _submit_profile(self):
        if not self.database_ready:
            self.profile_status_label.configure(text="Database unavailable. Configure MySQL first.")
            return

        payload = {
            "name": self.profile_name_entry.get().strip(),
            "email": self.profile_email_entry.get().strip(),
            "phone": self.profile_phone_entry.get().strip(),
            "role": self.profile_role_entry.get().strip() or "Member",
            "skills": self.profile_skills_entry.get().strip(),
        }
        if not payload["name"] or not payload["email"]:
            self.profile_status_label.configure(text="Name and email are required.")
            return

        try:
            update_profile(self.profile_id, payload)
            self.profile_status_label.configure(text="Profile updated successfully.")
        except Exception as exc:
            self.profile_status_label.configure(text=f"Unable to update profile: {exc}")

    def show_profile(self):
        self.clear_content()
        ctk.CTkLabel(self.content, text="Profile", font=ctk.CTkFont(size=24, weight="bold"), text_color=APP_THEME["text"]).pack(anchor="w", padx=24, pady=(24, 6))
        ctk.CTkLabel(self.content, text="Profile management and team settings.", font=ctk.CTkFont(size=13), text_color=APP_THEME["muted"]).pack(anchor="w", padx=24, pady=(0, 16))

        profile = None
        try:
            profile = get_profile_data()
        except Exception:
            profile = None

        form = ctk.CTkFrame(self.content, corner_radius=16, fg_color=APP_THEME["card"])
        form.pack(fill="x", padx=24, pady=(0, 16))

        self.profile_id = profile.get("id") if profile else None
        self.profile_name_entry = ctk.CTkEntry(form, placeholder_text="Full name")
        self.profile_name_entry.pack(fill="x", padx=16, pady=(16, 8))
        self.profile_email_entry = ctk.CTkEntry(form, placeholder_text="Email")
        self.profile_email_entry.pack(fill="x", padx=16, pady=4)
        self.profile_phone_entry = ctk.CTkEntry(form, placeholder_text="Phone")
        self.profile_phone_entry.pack(fill="x", padx=16, pady=4)
        self.profile_role_entry = ctk.CTkEntry(form, placeholder_text="Role")
        self.profile_role_entry.pack(fill="x", padx=16, pady=4)
        self.profile_skills_entry = ctk.CTkEntry(form, placeholder_text="Skills")
        self.profile_skills_entry.pack(fill="x", padx=16, pady=4)

        actions = ctk.CTkFrame(form, fg_color="transparent")
        actions.pack(fill="x", padx=16, pady=(8, 16))
        ctk.CTkButton(actions, text="Save Profile", fg_color=APP_THEME["accent"], command=self._submit_profile).pack(side="left")
        self.profile_status_label = ctk.CTkLabel(actions, text="", font=ctk.CTkFont(size=12), text_color=APP_THEME["muted"])
        self.profile_status_label.pack(side="left", padx=12)

        if profile:
            self.profile_name_entry.insert(0, profile.get("name", ""))
            self.profile_email_entry.insert(0, profile.get("email", ""))
            self.profile_phone_entry.insert(0, profile.get("phone", ""))
            self.profile_role_entry.insert(0, profile.get("role", ""))
            self.profile_skills_entry.insert(0, profile.get("skills", ""))
        else:
            self.profile_status_label.configure(text="No profile found yet.")
