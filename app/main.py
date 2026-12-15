
from __future__ import annotations

import sys

from app.graph import graph


def run_one(question: str) -> None:
   
    print(f"\n❯ {question}\n")

    result = graph.invoke({"question": question})

    if result.get("error"):
        print(f"⚠ Error: {result['error']}")
        return

    answer = result.get("final_answer", "(no answer)")
    print("=" * 64)
    print(answer)
    print("=" * 64)

    if result.get("needs_approval"):
        while True:
            choice = input("\nApprove this brief? [y/n]: ").strip().lower()
            if choice in ("y", "yes"):
                print("✓ Approved — brief is ready to send to the client.")
                return
            if choice in ("n", "no"):
                print("✗ Rejected — please revise before sending.")
                return
            print("Please answer y or n.")


def main() -> None:
    if len(sys.argv) > 1:
        run_one(" ".join(sys.argv[1:]))
        return

    print("Spend Analysis Agent — interactive mode")
    print("Examples:")
    print("  - Show the top 5 suppliers by spend")
    print("  - What is the purchase order approval limit?")
    print("  - Which categories have maverick spend?")
    print("  - Tell me about tail spend")
    print()
    while True:
        try:
            q = input("Ask a question (or 'quit'): ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not q or q.lower() in ("quit", "exit", "q"):
            break
        run_one(q)


if __name__ == "__main__":
    main()