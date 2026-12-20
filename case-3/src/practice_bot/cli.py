from practice_bot.bot import PracticeBot


def main() -> None:
    bot = PracticeBot()
    print("Помощник по практике. Для выхода введите /exit.")
    while True:
        try:
            question = input("Вы: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if question.casefold() == "/exit":
            break
        print(f"Бот: {bot.respond(question)}")


if __name__ == "__main__":
    main()
