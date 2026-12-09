from app.ui.main_window import MainWindow


def test_resolve_project_form_ids_falls_back_to_safe_defaults():
    window = MainWindow.__new__(MainWindow)
    window.project_category_options = []
    window.project_user_options = []
    window.project_category_ids = {}
    window.project_user_ids = {}

    category_id, created_by = window._resolve_project_form_ids()

    assert category_id == 1
    assert created_by == 1
