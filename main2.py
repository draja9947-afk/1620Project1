#A.i. was used in the identifying and fixing of errors and bugs.
"""Main entry point for the PyQt6 Grades GUI application"""
import sys
from PyQt6.QtWidgets import QApplication
from grade_controller import GradeController
from grade_models import GradeStorageManager

def main() -> None:
    """Initiates the QApplication and launches Grades GUI."""
    try:
        app: QApplication = QApplication(sys.argv)
        storage_manager: GradeStorageManager = GradeStorageManager("grades.csv")
        controller: GradeController = GradeController(storage_manager)
        controller.show()
        sys.exit(app.exec())
    except Exception as exc:
        print(f"Fatal application error: {exc}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()