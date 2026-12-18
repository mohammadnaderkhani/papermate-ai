
try:
    from .agent import PaperMateAgent
except ImportError:
    from agent import PaperMateAgent


def main():
    agent = PaperMateAgent()

    print("=" * 50)
    print("Welcome to PaperMate AI")
    print("Your Academic Research Assistant")
    print("=" * 50)

    print("\nYou can ask me to:")
    print("- Search for academic papers")
    print("- Summarize research papers")
    print("- Compare multiple papers")
    print("\nType 'exit' to quit.\n")

    while True:
        user_input = input("You: ").strip()

        if not user_input:
            continue

        if user_input.lower() in ["exit", "quit"]:
            print("\nPaperMate: Goodbye!")
            break

        try:
            response = agent.chat(user_input)
            print("\nPaperMate:", response)

        except Exception as error:
            print("\nError:", str(error))

        print()


if __name__ == "__main__":
    main()
