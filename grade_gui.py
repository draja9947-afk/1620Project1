#A.i. was used in the identifying and fixing of errors and bugs.
"""PyQT6 graphical user interface for the Grades application"""
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QFormLayout, QHBoxLayout, QLabel, QLineEdit, QMainWindow, QPushButton, QVBoxLayout, QWidget

# Double underscores were used instead of single underscores because name mangling
# prevents subclasses from accidentally overriding attributes or bypass validation.
# Helps in @property by hiding raw data inside the class so external code
# can't interfere.
class GradesWindow(QMainWindow):
    """Main window managing layout and dynamic score widgets."""
    def __init__(self) -> None:
        """Initiates the main GUI window and widgets in it."""
        super().__init__()
        self.setWindowTitle("Grades")
        self.setFixedWidth(360)

        self.__central_widget: QWidget = QWidget(self)
        self.setCentralWidget(self.__central_widget)

        self.__main_layout: QVBoxLayout = QVBoxLayout(self.__central_widget)
        self.__main_layout.setContentsMargins(20, 20, 20, 20)
        self.__main_layout.setSpacing(12)

        self.__top_form: QFormLayout = QFormLayout()
        self.__name_input: QLineEdit = QLineEdit()
        self.__attempts_input: QLineEdit = QLineEdit()
        self.__top_form.addRow("Student name:", self.__name_input)
        self.__top_form.addRow("No. of attempts:", self.__attempts_input)
        self.__main_layout.addLayout(self.__top_form)

        self.__scores_form: QFormLayout = QFormLayout()
        self.__score_inputs: list[QLineEdit] = []
        self.__main_layout.addLayout(self.__scores_form)
        button_row: QHBoxLayout = QHBoxLayout()
        self.__submit_button: QPushButton = QPushButton("SUBMIT")
        self.__submit_button.setFixedWidth(140)
        button_row.addStretch()
        button_row.addWidget(self.__submit_button)
        button_row.addStretch()
        self.__main_layout.addLayout(button_row)

        self.__status_label: QLabel = QLabel("")
        self.__status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.__status_label.setWordWrap(True)
        self.__main_layout.addWidget(self.__status_label)

    @property
    def attempts_input(self) -> QLineEdit:
        """Returns the attempts QLineEdit widget."""
        return self.__attempts_input

    @property
    def submit_button(self) -> QPushButton:
        """Returns the submit QPushButton widget."""
        return self.__submit_button

    def get_student_name(self) -> str:
        """Returns the student name as raw text."""
        return self.__name_input.text()

    def get_attempts_text(self) -> str:
        """Returns the attempts text as raw text."""
        return self.__attempts_input.text()

    def get_score_texts(self) -> list[str]:
        """Returns the score texts as raw text."""
        return [field.text() for field in self.__score_inputs]

    def rebuild_score_fields(self, count: int) -> None:
        """Rebuilds dynamic score input fields based on attempt(s).
        Args:
            count: Number of scores on display"""
        while self.__scores_form.count():
            item = self.__scores_form.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()

        self.__score_inputs.clear()

        for index in range(1, count + 1):
            score_field: QLineEdit = QLineEdit()
            self.__scores_form.addRow(f"Score {index}:", score_field)
            self.__score_inputs.append(score_field)

        self.adjustSize()

    def set_status_message(self, message: str) -> None:
        """Message: text to display"""
        self.__status_label.setText(message)

    def clear_inputs(self) -> None:
        """Clear all text boxes and removes the dynamic score fields."""
        self.__name_input.clear()
        self.__attempts_input.clear()
        self.rebuild_score_fields(0)
