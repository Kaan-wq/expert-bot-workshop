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
