import re
from typing import List, Set, Tuple


class EmailNotValidError(Exception):
    def __init__(self, message: str):
        self.message = message
        super().__init__(self.message)


class Teacher:
    def __init__(self, first_name: str, last_name: str, age: int, email: str, can_teach_subjects: Set[str]):
        self.first_name = first_name
        self.last_name = last_name
        self.age = age
        self.email = self._email(email)
        self.can_teach_subjects: Set[str] = set(can_teach_subjects)
        self.assigned_subjects: Set[str] = set()

    def _email(self, email: str) -> str:
        if not isinstance(email, str):
            raise EmailNotValidError("Email must be a string")

        email = email.strip()
        # Спрощена перевірка email — достатня для навчальних цілей
        if not re.match(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$", email):
            raise EmailNotValidError("Email must be a valid email address")

        return email.lower()

    def assign_subjects(self, subjects: Set[str]) -> Set[str]:
        """
        Призначає викладачу ті предмети з 'subjects', які він може викладати.
        Повертає множину призначених предметів.
        """
        self.assigned_subjects = self.can_teach_subjects & subjects
        return set(self.assigned_subjects)

    def valid_teach_subjects(self, subjects: Set[str]) -> Set[str]:
        """
        Повертає перетин предметів, які потрібно покрити, з предметами,
        які викладач може викладати.
        """
        if not isinstance(subjects, set):
            raise TypeError("Subjects must be a set")
        return subjects & self.can_teach_subjects

    def __str__(self) -> str:
        can_teach_sorted = ", ".join(sorted(self.can_teach_subjects))
        return f"{self.first_name} {self.last_name}, {self.age} років, email: {self.email}, \n\tвикладає предмети: {can_teach_sorted}"


def _is_better_candidate(current: Teacher, challenger: Teacher, cover_subjects: Set[str]) -> bool:
    """
    Порівняння двох кандидатів для поточного кроку:
    1) Більша кількість покритих предметів — краще
    2) При рівності — молодший вік — краще
    3) При повній рівності — лексикографічно менше (прізвище, ім'я) — краще
    """
    curr_count = len(current.valid_teach_subjects(cover_subjects))
    chall_count = len(challenger.valid_teach_subjects(cover_subjects))

    if chall_count > curr_count:
        return True
    if chall_count < curr_count:
        return False

    # Тай-брейкер: менший вік
    if challenger.age < current.age:
        return True
    if challenger.age > current.age:
        return False

    # Фінальний тай-брейкер: лексикографічне порівняння прізвища/імені
    return (challenger.last_name, challenger.first_name) < (current.last_name, current.first_name)


def create_schedule(subjects: Set[str], teachers: List[Teacher]) -> List[Tuple[Teacher, Set[str]]]:
    """
    Створює розклад так, щоб покрити всі предмети з 'subjects'
    використовуючи жадібний вибір найкращого викладача на кожному кроці.

    Повертає список кортежів (Teacher, призначені_йому_предмети).
    Якщо покриття неможливе — повертає порожній список.
    """
    # Перевірка типів вхідних даних
    if not isinstance(subjects, set):
        raise TypeError("Subjects must be a set")
    if not isinstance(teachers, list) or not all(isinstance(t, Teacher) for t in teachers):
        raise TypeError("Teachers must be a list of Teacher")

    schedule: List[Tuple[Teacher, Set[str]]] = []
    cover_subjects = set(subjects)  # локальна копія, щоб не мутувати вхід

    while cover_subjects:
        match_teacher = None

        for teacher in teachers:
            valid_count = len(teacher.valid_teach_subjects(cover_subjects))
            if valid_count == 0:
                continue

            if match_teacher is None:
                match_teacher = teacher
                continue

            if _is_better_candidate(match_teacher, teacher, cover_subjects):
                match_teacher = teacher

        if not match_teacher:
            # Немає викладача, що може покрити залишок
            return []

        assigned = match_teacher.assign_subjects(cover_subjects)
        cover_subjects -= assigned
        schedule.append((match_teacher, assigned))

    return schedule


if __name__ == '__main__':
    # Множина предметів
    subjects = {'Математика', 'Фізика', 'Хімія', 'Інформатика', 'Біологія'}

    teachers = [
        Teacher("Олександр", "Іваненко", 45,
                "o.ivanenko@example.com", {"Математика", "Фізика"}),
        Teacher("Марія", "Петренко", 38, "m.petrenko@example.com", {"Хімія"}),
        Teacher("Сергій", "Коваленко", 50, "s.kovalenko@example.com",
                {"Інформатика", "Математика"}),
        Teacher("Наталія", "Шевченко", 29,
                "n.shevchenko@example.com", {"Біологія", "Хімія"}),
        Teacher("Дмитро", "Бондаренко", 35,
                "d.bondarenko@example.com", {"Фізика", "Інформатика"}),
        Teacher("Олена", "Гриценко", 42,
                "o.grytsenko@example.com", {"Біологія"}),
    ]

    print("Викладачі:")
    print("\n\n".join(str(t)
          for t in sorted(teachers, key=lambda x: (x.last_name, x.first_name))))

    schedule = create_schedule(subjects, teachers)

    print('-' * 20)

    if schedule:
        print("\nРозклад занять:")
        for teacher, assigned in schedule:
            assigned_sorted = ", ".join(sorted(assigned))
            print(
                f"{teacher.first_name} {teacher.last_name}, {teacher.age} років, email: {teacher.email}")
            print(f"   Викладає предмети: {assigned_sorted}\n")
    else:
        print("Неможливо покрити всі предмети наявними викладачами.")
