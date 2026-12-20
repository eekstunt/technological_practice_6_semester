from nltk.tokenize import WordPunctTokenizer
from pydantic import BaseModel, Field
from pymorphy3 import MorphAnalyzer


class Checklist(BaseModel):
    university: str = Field(min_length=1)
    organization: str = Field(min_length=1)


DOCUMENTS = Checklist(
    university="Индивидуальное задание с датами и подписью, подписанный отчёт с ответами на кейсы и аттестационный лист с вашими данными.",
    organization="Для профильной организации добавьте скан подписанного договора и заверенную справку о прохождении практики.",
)
GREETING = "Привет! Как могу помочь? Спросите о документах, сроках сдачи или месте практики."
FAREWELL = "До свидания! Удачной практики."
THANKS = "Пожалуйста! Если появятся вопросы о практике, спрашивайте."
CAPABILITIES = (
    "Я подскажу, где пройти практику, какие документы собрать, как оформить задание и отчёт, "
    "когда сдавать комплект и к кому обратиться."
)
CONTACTS = "Напишите руководителю практики в диалоге LMS или обратитесь к персональному куратору."
DEADLINE = "Прикрепите комплект в поле «Ответ» в LMS не позднее следующего дня после окончания практики."
LATE = (
    "Комплект нужно сдать не позднее следующего дня после окончания практики. Если не успеваете, "
    "заранее напишите руководителю практики в диалоге LMS."
)
UPLOAD_PROBLEM = (
    "Если бланк не открывается, нажмите на ссылку правой кнопкой и выберите «Сохранить ссылку как...». "
    "Если не получается прикрепить файл в поле «Ответ», напишите руководителю практики или персональному куратору."
)
PRACTICE_DATES = "Даты начала и окончания практики указаны в календарном графике в личном кабинете."
CONTRACT = (
    "Для практики в профильной организации передайте подписанный договор с печатью в деканат "
    "не позднее чем за 30 календарных дней до начала практики."
)
ASSIGNMENT = (
    "В индивидуальном задании укажите место и срок практики. На последнем листе поставьте дату "
    "первого дня практики и электронную подпись."
)
REPORT = (
    "Подпишите титульный лист. В таблице дайте развёрнутые ответы на все пять кейсов. "
    "В конце поставьте дату последнего дня практики и электронную подпись."
)
ATTESTATION = (
    "В аттестационном листе заполните шапку: ФИО, группу, объём часов и даты практики. "
    "Оценку и заключение ставит руководитель."
)
APPLICATION = (
    "В теме 5 заявление в комплект не входит. Если руководитель практики попросит заявление "
    "на практику на базе университета, приложите его в PDF вместе с остальными документами."
)
REFERENCE = "Справку оформляет профильная организация. Нужны подпись ответственного лица и печать при наличии."
LOCATION = "Практику можно пройти в университете или в профильной организации на должности по специальности."
DURATION = "Практика длится 6 недель и занимает 324 академических часа."
NO_PAPERS_AT_UNIVERSITY = (
    "При практике в университете справка не нужна. Договор с профильной организацией тоже не требуется."
)
TEMPLATES = "Откройте курс практики в LMS. Вам нужна тема 5 «Комплект отчётной документации по практике»."
CLARIFY = "Уточните, пожалуйста, что вас интересует: состав комплекта или срок сдачи?"
UNKNOWN = "Уточните вопрос. Я могу подсказать, где пройти практику, какие документы нужны и когда их сдавать."

GREETING_WORDS = {"привет", "здравствуйте", "здравствуй", "добрый", "приветствовать"}
FAREWELL_WORDS = {"пока", "свидание"}
THANKS_WORDS = {"спасибо", "благодарить", "благодарность"}
SIGNING_WORDS = {"заполнить", "оформить", "писать", "написать", "подписать", "составить", "подпись", "дата"}
PROBLEM_WORDS = {"ошибка", "сбой", "открываться", "получаться", "мочь", "загружаться"}


class PracticeBot:
    def __init__(self) -> None:
        self.tokenizer = WordPunctTokenizer()
        self.morphology = MorphAnalyzer()

    def normalize(self, text: str) -> set[str]:
        words = {
            self.morphology.parse(token.casefold())[0].normal_form.replace("ё", "е")
            for token in self.tokenizer.tokenize(text)
            if token.isalpha()
        }

        return {"отчет" if word == "отчот" else word for word in words}

    def respond(self, question: str) -> str:
        words = self.normalize(question)
        answer = self.answer_topic(words)
        greeted = bool(words & GREETING_WORDS)
        if answer != UNKNOWN:
            return f"Привет! {answer}" if greeted else answer
        if greeted:
            return GREETING
        if words & THANKS_WORDS:
            return THANKS
        if words & FAREWELL_WORDS:
            return FAREWELL
        if words & {"уметь", "умение"} or {"что", "ты", "мочь"} <= words:
            return CAPABILITIES
        return UNKNOWN

    def answer_topic(self, words: set[str]) -> str:
        documents = words & {"документ", "комплект", "бумага", "отчет", "задание", "аттестационный"}
        timing = words & {"когда", "срок", "дедлайн", "число"}
        submission = words & {"сдавать", "сдать", "сдача", "прикрепить", "загрузить", "отправить"}
        university = bool(words & {"университет", "вуз"}) and not words & {"организация", "работа", "предприятие"}
        if "практика" in words and words & {"длиться", "продолжительность", "неделя", "час"}:
            return DURATION
        if "практика" in words and words & {"начинаться", "заканчиваться", "начало", "окончание", "начаться"}:
            return PRACTICE_DATES
        if "заявление" in words:
            return APPLICATION
        if words & {"не"} and (words & PROBLEM_WORDS) and (submission or words & {"файл", "бланк", "ссылка"}):
            return UPLOAD_PROBLEM
        if words & {"поздно", "поздний", "опоздать", "просрочить", "продлить", "успевать", "успеть"}:
            return LATE
        if university and words & {"справка", "договор"}:
            return NO_PAPERS_AT_UNIVERSITY
        if words & {"бланк", "шаблон"} and words & {"где", "скачать", "найти", "взять"}:
            return TEMPLATES
        if "договор" in words:
            if "отчет" in words and timing:
                return f"{CONTRACT} {DEADLINE}"
            return CONTRACT
        if "справка" in words and not documents:
            return REFERENCE
        if {"кто", "писать", "практика"} <= words or words & {
            "наставник",
            "контакт",
            "связь",
            "руководитель",
            "куратор",
            "тьютор",
        }:
            return CONTACTS
        if "задание" in words and words & SIGNING_WORDS:
            return ASSIGNMENT
        if "аттестационный" in words and words & SIGNING_WORDS:
            return ATTESTATION
        if timing and (documents or submission or words & {"дедлайн", "срок"}):
            if "документ" in words and "срок" in words and not submission and "и" in words:
                return CLARIFY
            if "документ" in words and submission:
                return f"{DOCUMENTS.university} {DEADLINE}"
            return DEADLINE
        if "отчет" in words and words & SIGNING_WORDS:
            return REPORT
        if submission and "куда" in words:
            return DEADLINE
        if documents:
            if university:
                return DOCUMENTS.university
            return f"{DOCUMENTS.university} {DOCUMENTS.organization}"
        if words & {"место", "организация", "проходить", "университет", "пройти", "предприятие"}:
            return LOCATION
        return UNKNOWN
