from focusmate_voice.agents.orchestrator_agent import run_focusmate_turn


def main() -> None:
    print("FocusMate Voice - teste textual")
    print("Digite comandos. Use 'sair' para encerrar.")
    print()

    while True:
        user_text = input("> ").strip()

        if user_text.lower() in {"sair", "exit", "quit"}:
            break

        response = run_focusmate_turn(user_text)
        print(response)
        print()


if __name__ == "__main__":
    main()