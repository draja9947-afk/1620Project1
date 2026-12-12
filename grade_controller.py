#A.i. was used in the identifying and fixing of errors and bugs.
"""Controller logic connecting PyQt6 GUI events to data models and storage"""

from grade_gui import GradesWindow
from grade_models import GradeStorageManager, StudentGradeRecord

# The name mangling was used to keep methods like __connect_signals inside. Furthermore, other attributes like
# self.__storage are kept strictly private in GradeController and cannot be accidentally modified in main2.
class GradeController(GradesWindow):
    """Inherits from GRadesWindow to manage user interaction and validation."""

    def __init__(self, storage_manager: GradeStorageManager) -> None:
        """Initiates controller and binds UI signals.
        Args:
            storage_manager: Storage manager instance for CSV persistence."""
        super().__init__()
        self.__storage: GradeStorageManager = storage_manager
        self.__connect_signals()

    def __connect_signals(self) -> None:
        """Connects GUI widget signals to private slots."""
        self.attempts_input.textChanged.connect(self.__handle_attempts_changed)
        self.submit_button.clicked.connect(self.__handle_submit)

    #Double underscores are used for name mangling in order to keep internal helper methods
    #strictly private to GradeController and avoid collisions with GradesWindow
    def __handle_attempts_changed(self, raw_text: str) -> None:
        """Updates dynamic score input fields when attempt input changes.
        Args:
            raw_text: Current string inside the attempts input box."""
        cleaned: str = raw_text.strip()
        if not cleaned:
            self.rebuild_score_fields(0)
            self.set_status_message("")
            return

        try:
            attempts: int = int(cleaned)
            if not (StudentGradeRecord.MIN_ATTEMPTS <= attempts <= StudentGradeRecord.MAX_ATTEMPTS):
                raise ValueError(f"Attempts must be between {StudentGradeRecord.MIN_ATTEMPTS} and {StudentGradeRecord.MAX_ATTEMPTS}.")
            self.rebuild_score_fields(attempts)
            self.set_status_message("")
        except ValueError as exc:
            self.rebuild_score_fields(0)
            msg: str = (str(exc) if "between" in str(exc) else "No of attempts must be an integer between 1 and 4.")
            self.set_status_message(msg)

    def __handle_submit(self) -> None:
        """Validates form inputs, creates a StudentGradeRecord and saves to CSV."""
        try:
            student_name: str = self.get_student_name()
            attempts_text: str = self.get_attempts_text().strip()

            if not attempts_text.isdigit():
                raise ValueError(f"Attempts must be an integer between 1 and 4.")

            attempts: int = int(attempts_text)
            parsed_scores: list[float] = self.__parse_score_inputs(attempts)

            record: StudentGradeRecord = StudentGradeRecord(student_name, attempts, parsed_scores)
            self.__storage.save_record(record)

            self.clear_inputs()
            self.set_status_message("Submitted")
        except ValueError as val_err:
            self.set_status_message(str(val_err))
        except RuntimeError as run_err:
            self.set_status_message(str(run_err))
        except Exception as unexpected_err:
            self.set_status_message(f"Unexpected error: {unexpected_err}")

    def __parse_score_inputs(self, expected_count: int) -> list[float]:
        """Parses text inputs from score fields to numeric values.
        Args:
            expected_count: Expected number of score entries.
        Returns:
            list of parsed float or int scores
        Raises:
            ValueError: If score input is missing, blank, or invalid."""
        raw_scores: list[str] = self.get_score_texts()
        if len(raw_scores) != expected_count:
            raise ValueError("Please enter a valid number of attempts.")

        parsed: list[float] = []
        for index, raw_val in enumerate(raw_scores, start=1): #Enumerate is used here to help tell which field(s)
            # failed validation.
            cleaned: str = raw_val.strip()
            if not cleaned:
                raise ValueError(f"Score {index} cannot be empty.")
            try:
                numeric_val = float(cleaned)
            except ValueError as exc:
                raise ValueError(f"Score {index} must be a valid number.") from exc
            parsed.append(numeric_val)
        return parsed
