from dataclasses import dataclass
from typing import Iterator


@dataclass
class Submission:

    student_id: str
    laboratory_id: str
    attempt: int
    score: float
    comment: str = ""

    def __post_init__(self) -> None:
        if self.student_id == "" or self.laboratory_id == "":
            raise ValueError("Идентификаторы не могут быть пустыми")
        if self.attempt <= 0:
            raise ValueError("Номер попытки должен быть положительным")
        if self.score < 0 or self.score > 100:
            raise ValueError("Результат должен быть от 0 до 100")


def submission_sort_key(submission: Submission) -> tuple[int, float]:
    return (submission.attempt, submission.score)


class Student:

    def __init__(self, student_id: str, name: str) -> None:
        if not Student.is_valid_student_id(student_id):
            raise ValueError("Некорректный идентификатор студента")
        self.student_id = student_id
        self.name = name
        self._submissions: list[Submission] = []

    @classmethod
    def from_full_name(cls, student_id: str, full_name: str) -> "Student":

        name = full_name.strip().title()
        return cls(student_id, name)

    @staticmethod
    def is_valid_student_id(student_id: str) -> bool:

        return student_id.isalnum()

    def add_submission(self, submission: Submission) -> None:
        self._submissions.append(submission)

    @property
    def submissions(self) -> tuple[Submission, ...]:
        return tuple(self._submissions)

    @property
    def average_score(self) -> float:

        if len(self._submissions) == 0:
            return 0.0
        total = 0
        for item in self._submissions:
            total += item.score
        return total / len(self._submissions)

    def best_score(self, laboratory_id: str) -> float:

        best = 0.0
        for item in self._submissions:
            if item.laboratory_id == laboratory_id and item.score > best:
                best = item.score
        return best

    def sorted_submissions(self) -> list[Submission]:

        return sorted(self._submissions, key=submission_sort_key)

    def __len__(self) -> int:
        return len(self._submissions)

    def __iter__(self) -> Iterator[Submission]:
        return iter(self._submissions)

    def __str__(self) -> str:
        return (
            f"{self.name} (ID: {self.student_id}), "
            f"работ: {len(self)}, средний балл: {self.average_score:.1f}"
        )

    def __repr__(self) -> str:
        return f"Student(student_id={self.student_id!r}, name={self.name!r})"


def get_average_score(student: Student) -> float:
    return student.average_score


class Course:
    def __init__(self) -> None:
        self._students: dict[str, Student] = {}

    def add_student(self, student: Student) -> None:
        if student.student_id in self._students:
            raise ValueError("Студент с таким идентификатором уже есть")
        self._students[student.student_id] = student

    def get_student(self, student_id: str) -> Student:
        return self._students[student_id]

    def submit(
        self,
        student_id: str,
        laboratory_id: str,
        score: float,
        comment: str = "",
    ) -> Submission:
        student = self.get_student(student_id)
        attempt = 1
        for item in student:
            if item.laboratory_id == laboratory_id:
                attempt += 1
        submission = Submission(student_id, laboratory_id, attempt, score, comment)
        student.add_submission(submission)
        return submission

    def top_students(self, limit: int = 3) -> list[Student]:
        ranked = sorted(self._students.values(), key=get_average_score, reverse=True)
        return ranked[:limit]

    def __contains__(self, student_id: str) -> bool:
        return student_id in self._students

    def __len__(self) -> int:
        return len(self._students)

    def __iter__(self) -> Iterator[Student]:

        return iter(self._students.values())

if __name__ == "__main__":
    # Создание курса, студентов и сдач
    course = Course()
    course.add_student(Student("1", "Анна Петрова"))
    course.add_student(Student.from_full_name("2", "  борис сидоров "))
    course.submit("1", "lab_01", 90)
    course.submit("1", "lab_01", 95, "Исправила")
    course.submit("2", "lab_01", 70)

    # len(), in и обход
    print("len(course):", len(course))
    print("'1' in course:", "1" in course)
    print("'99' in course:", "99" in course)
    for student in course:
        print(student)

    anna = course.get_student("1")
    print("len(anna):", len(anna))
    for item in anna:
        print(item)
    print("Средний балл:", anna.average_score)
    print("Лучший по lab_01:", anna.best_score("lab_01"))
    print(repr(anna))

    print("Лучший студент:", course.top_students(1)[0].name)

    # Некорректные данные
    try:
        course.submit("1", "lab_01", 150)
    except ValueError as error:
        print("Ошибка:", error)

    # Защита внутреннего списка
    try:
        anna.submissions.append("мусор")
    except AttributeError as error:
        print("Ошибка:", error)

    # Статический метод
    print(Student.is_valid_student_id("101"), Student.is_valid_student_id(""))

    # Сравнение и сортировка
    first = Submission("1", "lab_01", 1, 90)
    second = Submission("1", "lab_01", 1, 90)
    print("first == second:", first == second)

    other = Student("3", "Олег Орлов")
    other.add_submission(Submission("3", "lab_01", 2, 85))
    other.add_submission(Submission("3", "lab_02", 1, 70))
    other.add_submission(Submission("3", "lab_01", 1, 60))
    for item in other.sorted_submissions():
        print("Отсортировано:", item.laboratory_id, item.attempt, item.score)
    for item in other:
        print("Исходный порядок:", item.laboratory_id, item.attempt, item.score)