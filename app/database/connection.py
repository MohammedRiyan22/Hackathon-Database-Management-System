import mysql.connector
from mysql.connector import Error
from app.config import DB_CONFIG


class DatabaseUnavailableError(RuntimeError):
    pass


def get_connection():
    try:
        connection = mysql.connector.connect(**DB_CONFIG)
        return connection
    except Error as exc:
        raise DatabaseUnavailableError(f"Database connection failed: {exc}") from exc


def init_database():
    try:
        connection = get_connection()
    except DatabaseUnavailableError:
        # Try connecting without the database first to create it
        server_config = DB_CONFIG.copy()
        server_config.pop("database", None)
        try:
            connection = mysql.connector.connect(**server_config)
        except Error:
            return False

    cursor = connection.cursor()
    cursor.execute("CREATE DATABASE IF NOT EXISTS hackathon_workspace")
    cursor.execute("USE hackathon_workspace")
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(100) NOT NULL,
            email VARCHAR(100) UNIQUE NOT NULL,
            password VARCHAR(255) NOT NULL,
            role VARCHAR(50) DEFAULT 'Member',
            phone VARCHAR(20),
            skills TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS categories (
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(100) UNIQUE NOT NULL
        )
        """
    )
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS projects (
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(150) NOT NULL,
            problem_statement TEXT NOT NULL,
            category_id INT,
            technology_stack TEXT,
            github_link VARCHAR(255),
            start_date DATE,
            deadline DATE,
            status VARCHAR(50) DEFAULT 'Planning',
            priority VARCHAR(50) DEFAULT 'Medium',
            created_by INT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (category_id) REFERENCES categories(id),
            FOREIGN KEY (created_by) REFERENCES users(id)
        )
        """
    )
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS team_members (
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(100) NOT NULL,
            email VARCHAR(100) UNIQUE NOT NULL,
            phone VARCHAR(20),
            role VARCHAR(50) NOT NULL,
            skills TEXT,
            project_id INT,
            FOREIGN KEY (project_id) REFERENCES projects(id)
        )
        """
    )
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS tasks (
            id INT AUTO_INCREMENT PRIMARY KEY,
            title VARCHAR(150) NOT NULL,
            description TEXT,
            assigned_to INT,
            project_id INT,
            status VARCHAR(50) DEFAULT 'Pending',
            priority VARCHAR(50) DEFAULT 'Medium',
            deadline DATE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (assigned_to) REFERENCES users(id),
            FOREIGN KEY (project_id) REFERENCES projects(id)
        )
        """
    )
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS resources (
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(150) NOT NULL,
            type VARCHAR(50) NOT NULL,
            link VARCHAR(255),
            project_id INT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (project_id) REFERENCES projects(id)
        )
        """
    )
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS activity_logs (
            id INT AUTO_INCREMENT PRIMARY KEY,
            action VARCHAR(150) NOT NULL,
            details TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    connection.commit()
    connection.close()

    try:
        from app.database.repository import seed_data
        seed_data()
    except Exception:
        pass

    return True
