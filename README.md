# Hackathon Database Management System

Hackathon Database Management System is a desktop-based project management application built with Python, CustomTkinter, and MySQL. It provides a polished workspace for managing hackathon projects, team members, tasks, resources, and analytics.

## Features

- Dashboard with project metrics and activity
- Projects module for CRUD operations
- Teams module for member management
- Tasks module for assignment and progress tracking
- Resources module for links and assets
- Analytics module for project insights
- Profile section for user details and settings

## Requirements

- Python 3.10+
- MySQL Server running locally
- Windows PowerShell

## Setup

1. Open PowerShell in the project folder.
2. Create and activate a virtual environment in the current terminal:

```powershell
py -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.\.venv\Scripts\Activate.ps1
```

3. Install dependencies:

```powershell
pip install -r requirements.txt
```

4. Configure the database connection in the `.env` file:

```env
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_password
DB_NAME=hackathon_database_management_system
```

5. Run the application:

```powershell
python main.py
```

## Database Notes

- The app connects to a local MySQL server through the MySQL connector.
- If the database connection is unavailable, the app will still open in a limited mode, but full persistence will not work until MySQL is configured correctly.
- Ensure your MySQL server is running before using database-backed features.
- To verify the database in MySQL Workbench, connect to `localhost` using the same credentials from `.env`, then open the `hackathon_workspace` schema and inspect tables like `projects`, `team_members`, `tasks`, and `resources`.

### Connecting MySQL Workbench

1. Open MySQL Workbench.
2. Click the `+` icon next to `MySQL Connections`.
3. Set `Connection Name` to `Hackathon Database Management System`.
4. Set `Hostname` to `localhost`.
5. Set `Username` to the value in your `.env` file (for example `root`).
6. Click `Store in Vault...` to enter your MySQL password.
7. Click `Test Connection` to verify connectivity.
8. Click `OK` to save and open the connection.
9. After launching the app, refresh the schema view in Workbench to see any new tables or inserted records.

## Common Issues and Fixes

### 1. Python is not recognized

If `python` does not work, use:

```powershell
py main.py
```

### 2. Module not found errors

Make sure the virtual environment is activated in the same terminal session and dependencies are installed:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 3. MySQL connection failed

Check the following:

- MySQL Server is installed and running
- The `.env` file contains the correct host, user, password, and database name
- The MySQL user has permission to create and access the database

### 4. App opens but data does not save

This usually means the database connection is not available. Verify the MySQL credentials and server status.

### 5. Permission error while installing packages on Windows

If Windows blocks package installation, run PowerShell as Administrator and try again.

## Safe Shutdown

To close the project and Workbench safely:

1. Save any changes in the app and close the application window.
2. If you launched the app from PowerShell, stop the process by closing the terminal or pressing `Ctrl+C`.
3. In MySQL Workbench, close any open query tabs.
4. Use the `Server` menu and select `Disconnect from Server` if you want to end the active MySQL session safely.
5. Finally, close MySQL Workbench.

This ensures the app and MySQL server connections are terminated cleanly and prevents stale sessions.

## Project Structure

```text
app/
  config.py
  __init__.py
  database/
    connection.py
    repository.py
  models/
  ui/
  utils/
```

## Support

If you encounter issues, review this README first. The most common causes are missing dependencies, an inactive virtual environment, or incorrect MySQL configuration.
=======
# Hackathon Workspace

Hackathon Workspace is a desktop-based project management application built with Python, CustomTkinter, and MySQL. It provides a polished workspace for managing hackathon projects, team members, tasks, resources, and analytics.

## Features

- Dashboard with project metrics and activity
- Projects module for CRUD operations
- Teams module for member management
- Tasks module for assignment and progress tracking
- Resources module for links and assets
- Analytics module for project insights
- Profile section for user details and settings
- **Natural Language Quick Add** — on the Projects, Teams, Tasks and Resources
  pages, type a plain-English sentence and click **Parse & Create** to insert
  the record directly into MySQL. No API key or internet connection required.

## Requirements

- Python 3.10+
- MySQL Server running locally
- Windows PowerShell

## Setup

1. Open PowerShell in the project folder.
2. Create and activate a virtual environment in the current terminal:

```powershell
py -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.\.venv\Scripts\Activate.ps1
```

3. Install dependencies:

```powershell
pip install -r requirements.txt
```

4. Configure the database connection in the `.env` file:

```env
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_password
DB_NAME=hackathon_workspace
```

5. Run the application:

```powershell
python main.py
```

## Database Notes

- The app connects to a local MySQL server through the MySQL connector.
- If the database connection is unavailable, the app will still open in a limited mode, but full persistence will not work until MySQL is configured correctly.
- Ensure your MySQL server is running before using database-backed features.
- To verify the database in MySQL Workbench, connect to `localhost` using the same credentials from `.env`, then open the `hackathon_workspace` schema and inspect tables like `projects`, `team_members`, `tasks`, and `resources`.

### Connecting MySQL Workbench

1. Open MySQL Workbench.
2. Click the `+` icon next to `MySQL Connections`.
3. Set `Connection Name` to `Hackathon Workspace`.
4. Set `Hostname` to `localhost`.
5. Set `Username` to the value in your `.env` file (for example `root`).
6. Click `Store in Vault...` to enter your MySQL password.
7. Click `Test Connection` to verify connectivity.
8. Click `OK` to save and open the connection.
9. After launching the app, refresh the schema view in Workbench to see any new tables or inserted records.

## Common Issues and Fixes

### 1. Python is not recognized

If `python` does not work, use:

```powershell
py main.py
```

### 2. Module not found errors

Make sure the virtual environment is activated in the same terminal session and dependencies are installed:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 3. MySQL connection failed

Check the following:

- MySQL Server is installed and running
- The `.env` file contains the correct host, user, password, and database name
- The MySQL user has permission to create and access the database

### 4. App opens but data does not save

This usually means the database connection is not available. Verify the MySQL credentials and server status.

### 5. Permission error while installing packages on Windows

If Windows blocks package installation, run PowerShell as Administrator and try again.

## Safe Shutdown

To close the project and Workbench safely:

1. Save any changes in the app and close the application window.
2. If you launched the app from PowerShell, stop the process by closing the terminal or pressing `Ctrl+C`.
3. In MySQL Workbench, close any open query tabs.
4. Use the `Server` menu and select `Disconnect from Server` if you want to end the active MySQL session safely.
5. Finally, close MySQL Workbench.

This ensures the app and MySQL server connections are terminated cleanly and prevents stale sessions.

## Natural Language Quick Add

Each CRUD page (Projects, Teams, Tasks, Resources) includes a **Quick Add via
Natural Language** card. Type a sentence describing the record and click
**Parse & Create**. The parser is lightweight, rule-based and runs entirely
offline.

Example sentences:

```text
Create a project called Smart Campus App to automate parking allocation,
category AI, technology stack Python and OpenCV, deadline 2026-09-01,
status Active, priority High

Add a team member named Priya Shah, email priya@hackathon.com, phone +1-555-2222,
role Designer, skills Figma, for project Accessible AI Assistant

Create a task titled Finalize onboarding flow assigned to Maya Chen for project
Accessible AI Assistant, deadline 2026-08-20, priority High, status In Progress

Add a resource named Figma Design System of type Design,
link https://figma.com/design, for project Smart Campus App
```

Supported details include: names (via `called` / `named` / `titled` or the
sentence start), problem statements (`to automate`, `that solves`, ...),
categories, technology stacks, GitHub/design links, dates (YYYY-MM-DD,
DD Month YYYY or Month DD, YYYY), status and priority words, emails, phone
numbers, team roles/skills, project references (by name or ID) and assignees.
If a value cannot be recognised the record is created with a sensible default
and a note is shown in the status text next to the button.

## Project Structure

```text
app/
  config.py
  __init__.py
  database/
    connection.py
    repository.py
  models/
  ui/
  utils/
```

## Support

If you encounter issues, review this README first. The most common causes are missing dependencies, an inactive virtual environment, or incorrect MySQL configuration.
>>>>>>> 894b546 (Update Hackathon Workspace project)
