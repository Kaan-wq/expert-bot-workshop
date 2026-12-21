def check(condition, success="✅ Correct!", hint=""):
    """Tiny checker used in the exercises: prints ✅ or ❌ with a hint."""
    if condition is Ellipsis or condition is None:
        print("✋ You haven't filled in the blank yet (replace the ... with your answer).")
        return False
    if condition:
        print(success)
        return True
    print("❌ Not quite yet." + (f"\n   💡 Hint: {hint}" if hint else ""))
    return False


def ready_to_run(crew):
    """Before running a crew you designed: are all the blanks (...) filled in?"""
    missing = []
    for i, agent in enumerate(crew.agents, 1):
        for field in ("role", "goal", "backstory"):
            if str(getattr(agent, field, "")).strip() in ("", "..."):
                missing.append(f"agent {i}: {field}")
    for i, task in enumerate(crew.tasks, 1):
        for field in ("description", "expected_output"):
            if str(getattr(task, field, "")).strip() in ("", "..."):
                missing.append(f"task {i}: {field}")
    if missing:
        print("✋ Some blanks are still empty: " + ", ".join(missing))
        return False
    print("✅ Your crew is complete. Let's go!")
    return True
