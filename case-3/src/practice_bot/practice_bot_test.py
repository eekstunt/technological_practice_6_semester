import pytest

from practice_bot.bot import PracticeBot
from practice_bot.cli import main


@pytest.fixture(scope="module")
def bot() -> PracticeBot:
    return PracticeBot()


@pytest.mark.parametrize(
    ("question", "expected"),
    [
        ("Какие документы нужны?", "Индивидуальное задание"),
        ("Расскажи об отчётах", "Индивидуальное задание"),
        ("Какой срок сдачи?", "следующего дня"),
        ("Где можно проходить практику?", "профильной организации"),
        ("Как связаться с куратором?", "руководителю практики"),
        ("", "Уточните вопрос"),
        ("Как приготовить борщ?", "Уточните вопрос"),
        ("Документы и сроки", "Уточните, пожалуйста"),
        ("Кому писать по поводу практики?", "куратору"),
        ("Где скачать бланки?", "тема 5"),
        ("Как заполнить отчот?", "таблице"),
        ("Где поставить подпись в отчёте?", "титульный лист"),
        ("Куда отправить документы?", "«Ответ»"),
        ("Нужно ли сдавать справку в вузе?", "не нужна"),
        ("Сколько часов занимает практика?", "324"),
        ("Кто мой наставник?", "куратору"),
    ],
)
def test_respond_recognizes_topic(bot: PracticeBot, question: str, expected: str) -> None:
    # Arrange & Act
    answer = bot.respond(question)

    # Assert
    assert expected in answer


@pytest.mark.parametrize(
    ("question", "expected"),
    [
        ("Привет", "Как могу помочь?"),
        ("Здравствуйте", "Как могу помочь?"),
        ("Добрый день", "Как могу помочь?"),
        ("Спасибо", "Пожалуйста"),
        ("Пока", "До свидания"),
        ("До свидания", "До свидания"),
        ("Что ты умеешь?", "Я подскажу"),
    ],
)
def test_respond_supports_small_talk(bot: PracticeBot, question: str, expected: str) -> None:
    # Arrange & Act
    answer = bot.respond(question)

    # Assert
    assert expected in answer


def test_respond_answers_question_after_greeting(bot: PracticeBot) -> None:
    # Arrange & Act
    answer = bot.respond("Привет! Какие документы нужны?")

    # Assert
    assert answer.startswith("Привет!")
    assert "Индивидуальное задание" in answer


@pytest.mark.parametrize(
    ("question", "required", "unexpected"),
    [
        ("Когда сдавать отчёт?", "следующего дня", "30 календарных"),
        ("Когда нужно заключить договор?", "30 календарных", "следующего дня"),
        ("Какой срок у договора?", "30 календарных", "следующего дня"),
        ("Какие документы нужны в университете?", "аттестационный лист", "договор"),
        ("Что из документов нужно по месту работы?", "заверенную справку", "Уточните"),
        ("Какие документы и отчёты нужны для практики в организации?", "скан подписанного договора", "Уточните"),
        ("Какие документы и когда сдавать?", "следующего дня", "договор"),
        ("Как заполнить отчет?", "таблице", "справку"),
        ("Где взять справку?", "ответственного лица", "30 календарных"),
        ("Когда будет дождь?", "Уточните", "следующего дня"),
        ("Когда сдать договор и отчёт?", "30 календарных дней", "Уточните"),
        ("Когда сдать договор и отчёт?", "следующего дня", "Уточните"),
        ("Как подписать задание?", "первого дня практики", "последнего дня"),
        ("Какую дату ставить в задании?", "первого дня практики", "последнего дня"),
        ("Как заполнить аттестационный лист?", "шапку", "таблице"),
        ("Можно ли сдать отчёт позже?", "руководителю", "Индивидуальное задание"),
        ("Не успеваю сдать отчёт", "руководителю", "Индивидуальное задание"),
        ("Что делать, если не могу загрузить отчёт?", "куратору", "Индивидуальное задание"),
        ("Не открывается бланк", "Сохранить ссылку как", "Уточните"),
        ("Когда начинается практика?", "календарном графике", "Уточните"),
        ("Нужно ли заявление?", "заявление", "Уточните"),
    ],
)
def test_respond_matches_context(bot: PracticeBot, question: str, required: str, unexpected: str) -> None:
    # Arrange & Act
    answer = bot.respond(question)

    # Assert
    assert required in answer
    assert unexpected not in answer


def test_cli_answers_question_and_exits(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    # Arrange
    questions = iter(["Какие документы нужны?", "/exit"])
    monkeypatch.setattr("builtins.input", lambda _: next(questions))

    # Act
    main()

    # Assert
    assert "Индивидуальное задание" in capsys.readouterr().out


def test_cli_handles_end_of_input(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    # Arrange
    def end_input(_: str) -> str:
        raise EOFError

    monkeypatch.setattr("builtins.input", end_input)

    # Act
    main()

    # Assert
    assert "Помощник по практике" in capsys.readouterr().out
