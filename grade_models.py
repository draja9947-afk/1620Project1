#A.i. was used in the identifying and fixing of errors and bugs.
"""Data models and file storage managers"""
import csv
import os

# Double underscores were used instead of single underscores because name mangling
# prevents subclasses from accidentally overriding attributes or bypass validation.
# Helps in @property by hiding raw data inside the class so external code
# can't interfere.
class Person:
    """Base class representing a person with a name"""
    def __init__(self, student_name: str) -> None:
        """Initiates and validates a Person instance.
        Args:
            student_name: Full name of person
        Raises:
            ValueError: If name fails validation"""
        self.__student_name: str = self.__validate_name(student_name)

    def __validate_name(self, name: str) -> str:
        """Validates student name is not blank."""
        cleaned_name: str = name.strip()
        if not cleaned_name:
            raise ValueError("Student name must not be empty.")
        return cleaned_name

    @property
    def student_name(self):
        """Returns the valid student name"""
        return self.__student_name

class StudentGradeRecord(Person):
    """Represents a valid student grade record with encapsulated attributes"""
    MAX_ATTEMPTS: int = 4
    MIN_ATTEMPTS: int = 1
    MIN_SCORE: float = 0.0
    MAX_SCORE: float = 100.0

    def __init__(self, student_name: str, attempts: int, scores: list[float]) -> None:
        """Initiates and validates a StudentGradeRecord instance.
        Args:
            student_name: Full name of student
            attempts: Number of exam/assignment attempts from 1 to 4
            scores: A list of numeric scores corresponding to each attempt

        Raises:
            ValueError: If the name, attempts or scores fail validation"""
        super().__init__(student_name)
        self.__attempts: int=self.__validate_attempts(attempts)
        self.__scores: list[float] = self.__validate_scores(scores)

    def __validate_name(self, name: str) -> str:
        """Validates student name is not blank"""
        if not isinstance(name, str) or not name.strip():
            raise ValueError("Student name cannot be blank.")
        return name.strip()

    def __validate_attempts(self, attempts: int) -> int:
        """Validates that the attempt succeeds if in [1, 4] and fails if outside [1, 4]"""
        if not isinstance(attempts, int) or not (self.MIN_ATTEMPTS <= attempts <= self.MAX_ATTEMPTS):
            raise ValueError("Attempts must be between {self.MIN_ATTEMPTS} and {self.MAX_ATTEMPTS}")
        return attempts

    def __validate_scores(self, scores):
        """Validates score must match attempt count and fall within range [0.0, 100.0]"""
        if len(scores) != self.__attempts:
            raise ValueError("Number of scores must match the number of attempts.")

        validated_scores: list[float] = []
        for index, score in enumerate(scores, start=1):
            if not (self.MIN_SCORE <= score <= self.MAX_SCORE):
                raise ValueError(f"Score {index} must be between 0 and 100.")
            formatted_score: float = int(score) if float(score).is_integer() else round(float(score), 2)
            validated_scores.append(formatted_score)
        return validated_scores

    def attempts(self) -> int:
        """Returns the number of attempts"""
        return self.__attempts

    def scores(self) -> list[float]:
        """Returns a copy of the validated scores."""
        return list(self.__scores)

    def get_padded_scores(self) -> list[float]:
        """Returns scores padded with 0 up to MAX_ATTEMPTS."""
        padding_count: int = self.MAX_ATTEMPTS - len(self.__scores)
        return list(self.__scores) + [0] * padding_count

    def calculate_final_grade(self) -> float:
        """Calculates the highest attempted score as final grade."""
        highest: float = max(self.__scores)
        return int(highest) if float(highest).is_integer() else round(float(highest), 2)

class GradeStorageManager:
    """Manages the reading, writing and summarizing student grades in a CSV file."""

    HEADER: list[str] = ["Name", "Score 1", "Score 2", "Score 3", "Score 4", "Final"]
    SUMMARY_LABELS: set[str] = {"Class Average", "Highest", "Lowest"}

    def __init__(self, file_path: str = "grades.csv") -> None:
        """Initiates the storage manager with a CSV file path.
        Args:
            file_path : Destination CSV filename"""
        self.__file_path: str = file_path

    def file_path(self) -> str:
        """Returns configured csv file path."""
        return self.__file_path

    def save_record(self, record: StudentGradeRecord) -> None:
        """Appends a student grade record and updates computational summary rows.
        Args:
            record: Validated StudentGradeRecord instance.
        Raises:
            RuntimeError: If an I/O or CSV formatted error occurs"""
        try:
            existing_rows: list[list[str]] = self.__load_student_rows()
            new_row: list[str] = (
                [record.student_name] + [str(val) for val in record.get_padded_scores()] + [str(record.calculate_final_grade())]
            )
            existing_rows.append(new_row)
            summary_rows: list[list[str]] = self.__build_summary_rows(existing_rows)

            with open(self.__file_path, "w", newline="") as csv_file:
                writer = csv.writer(csv_file)
                writer.writerow(self.HEADER)
                writer.writerows(existing_rows)
                writer.writerows(summary_rows)
        except (OSError, csv.Error, ValueError) as exc:
            raise RuntimeError(f"Error saving record to CSV: {exc}") from exc

    def __load_student_rows(self) -> list[list[str]]:
        """Reads existing student rows while filtering out headers and summary rows."""
        if not os.path.exists(self.__file_path):
            return []

        student_rows: list[list[str]] = []
        with open(self.__file_path, "r", newline="") as csv_file:
            reader = list(csv.reader(csv_file))
            for row in reader[1:]:
                if row and row[0] not in self.SUMMARY_LABELS:
                    student_rows.append(row)
        return student_rows

    @staticmethod
    def __build_summary_rows(student_rows: list[list[str]]) -> list[list[str]]:
        """Computes highest, lowest and Class Average rows across all numeric columns."""
        num_students: int = len(student_rows)
        high_row: list[str] = ["Highest"]
        low_row: list[str] = ["Lowest"]
        avg_row: list[str] = ["Class Average"]

        for col_index in range(1, 6):
            values: list[float] = [float(row[col_index]) for row in student_rows]
            high_val: float = max(values)
            low_val: float = min(values)
            avg_val: float = round(sum(values) / num_students, 2)

            high_row.append(str(int(high_val) if high_val.is_integer() else high_val))
            low_row.append(str(int(low_val) if low_val.is_integer() else low_val))
            avg_row.append(str(int(avg_val) if avg_val.is_integer() else avg_val))
        return [high_row, low_row, avg_row]