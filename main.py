<<<<<<< HEAD
from app.database.connection import init_database
from app.ui.main_window import MainWindow


if __name__ == "__main__":
    database_ready = init_database()
    app = MainWindow(database_ready=database_ready)
    app.mainloop()
=======
from app.database.connection import init_database
from app.ui.main_window import MainWindow


if __name__ == "__main__":
    database_ready = init_database()
    app = MainWindow(database_ready=database_ready)
    app.mainloop()
>>>>>>> 894b546 (Update Hackathon Workspace project)
