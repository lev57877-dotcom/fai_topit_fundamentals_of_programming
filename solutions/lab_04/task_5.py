
from abc import ABC, abstractmethod
from datetime import datetime
from typing import Callable, Iterator

from task_4 import Submission


class CourseEvent(ABC):

    def __init__(self) -> None:
        self.created_at = datetime.now()

    @property
    @abstractmethod
    def student_id(self) -> str:
        ...

    @abstractmethod
    def describe(self) -> str:
        ...


class SubmissionEvent(CourseEvent):

    def __init__(self, submission: Submission) -> None:
        super().__init__()
        self.submission = submission

    @property
    def student_id(self) -> str:
        return self.submission.student_id

    @property
    def score(self) -> float:
        return self.submission.score

    def describe(self) -> str:
        return (
            f"сдана работа {self.submission.laboratory_id}, "
            f"попытка {self.submission.attempt}, балл {self.submission.score}"
        )


class AttendanceEvent(CourseEvent):

    def __init__(self, student_id: str, lesson: str, present: bool = True) -> None:
        super().__init__()
        self._student_id = student_id
        self.lesson = lesson
        self.present = present

    @property
    def student_id(self) -> str:
        return self._student_id

    def describe(self) -> str:
        if self.present:
            return f"занятие «{self.lesson}»: присутствует"
        return f"занятие «{self.lesson}»: отсутствует"


class CommentEvent(CourseEvent):

    def __init__(self, student_id: str, text: str) -> None:
        super().__init__()
        self._student_id = student_id
        self.text = text

    @property
    def student_id(self) -> str:
        return self._student_id

    def describe(self) -> str:
        return f"комментарий: {self.text}"


class CourseJournal:

    def __init__(self) -> None:
        self._events: list[CourseEvent] = []

    def add(self, event: CourseEvent) -> None:
        self._events.append(event)

    def events_for_student(self, student_id: str) -> Iterator[CourseEvent]:
        for event in self._events:
            if event.student_id == student_id:
                yield event

    def events_by_type(self, event_type: type) -> Iterator[CourseEvent]:
        for event in self._events:
            if isinstance(event, event_type):
                yield event

    def summary(self) -> dict:
        by_type = {}
        for event in self._events:
            name = type(event).__name__
            if name in by_type:
                by_type[name] += 1
            else:
                by_type[name] = 1
        return {"total": len(self._events), "by_type": by_type}

    def __len__(self) -> int:
        return len(self._events)

    def __iter__(self) -> Iterator[CourseEvent]:
        return iter(self._events)

    def __getitem__(self, index):
        return self._events[index]

    def __str__(self) -> str:
        return f"Журнал событий курса: {len(self)} шт."

    def __repr__(self) -> str:
        return f"CourseJournal(events={len(self)})"


def render_timeline(events) -> str:
    lines = []
    for event in events:
        time_text = event.created_at.strftime("%H:%M:%S")
        lines.append(f"[{time_text}] студент {event.student_id}: {event.describe()}")
    return "\n".join(lines)


class ScoreView:

    def __init__(self, journal: CourseJournal) -> None:
        self._journal = journal

    def __iter__(self) -> Iterator[float]:
        for event in self._journal:
            if isinstance(event, SubmissionEvent):
                yield event.score


class DeadlineEvent(CourseEvent):

    def __init__(self, student_id: str, laboratory_id: str, deadline: str) -> None:
        super().__init__()
        self._student_id = student_id
        self.laboratory_id = laboratory_id
        self.deadline = deadline

    @property
    def student_id(self) -> str:
        return self._student_id

    def describe(self) -> str:
        return f"срок сдачи {self.laboratory_id}: до {self.deadline}"


class FilteredJournalView:

    def __init__(self, journal: CourseJournal, predicate: Callable) -> None:
        self._journal = journal
        self._predicate = predicate

    def __iter__(self) -> Iterator[CourseEvent]:
        for event in self._journal:
            if self._predicate(event):
                yield event


if __name__ == "__main__":
    journal = CourseJournal()
    journal.add(AttendanceEvent("1", "Лекция 1"))
    journal.add(AttendanceEvent("2", "Лекция 1"))
    journal.add(AttendanceEvent("3", "Лекция 1", present=False))
    journal.add(SubmissionEvent(Submission("1", "lab_01", 1, 60)))
    journal.add(SubmissionEvent(Submission("2", "lab_01", 1, 85)))
    journal.add(CommentEvent("1", "Нужно доработать"))
    journal.add(SubmissionEvent(Submission("1", "lab_01", 2, 95)))
    journal.add(SubmissionEvent(Submission("3", "lab_01", 1, 70)))
    journal.add(CommentEvent("3", "Приходите на консультацию"))
    journal.add(AttendanceEvent("2", "Лекция 2"))
    journal.add(DeadlineEvent("1", "lab_02", "20.12.2026"))

    try:
        CourseEvent()
    except TypeError as error:
        print("Ошибка:", error)

    print("\nЖурнал:", len(journal), journal, repr(journal))
    print("Summary:", journal.summary())

    print("\nСобытия студента 1:")
    for event in journal.events_for_student("1"):
        print(" ", event.describe())

    print("\nСобытия типа CommentEvent:")
    for event in journal.events_by_type(CommentEvent):
        print(" ", event.student_id, event.describe())

    print("\nСрез journal[3:7]:")
    for event in journal[3:7]:
        print(" ", event.describe())

    print("\nВременная шкала:")
    print(render_timeline(journal))

    scores = ScoreView(journal)
    print("\nБаллы:", list(scores), list(scores))
    print("max:", max(scores), "min:", min(scores), "sum:", sum(scores))

    print("\n# Практическое расширение")
    print("DeadlineEvent в шкале без изменения render_timeline:")
    print(render_timeline(journal.events_by_type(DeadlineEvent)))

    def is_comment(event):
        return isinstance(event, CommentEvent)

    comments = FilteredJournalView(journal, is_comment)
    student_two = FilteredJournalView(journal, lambda event: event.student_id == "2")

    print("\nКомментарии (именованная функция):")
    print(render_timeline(comments))
    print("\nСтудент 2 (lambda), первый обход:", len(list(student_two)))
    print("Студент 2 (lambda), второй обход: ", len(list(student_two)))
