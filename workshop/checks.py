from .i18n import t


def check(condition, success="✅ Correct!", hint=""):
    """Tiny checker used in the exercises: prints ✅ or ❌ with a hint."""
    if condition is Ellipsis or condition is None:
        print(t("✋ You haven't filled in the blank yet (replace the ... with your answer).",
                "✋ Tu n'as pas encore rempli le blanc (remplace les ... par ta réponse)."))
        return False
    if condition:
        print(success)
        return True
    print(t("❌ Not quite yet.", "❌ Pas encore tout à fait.") + (f"\n   💡 {t('Hint', 'Indice')} : {hint}" if hint else ""))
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
                missing.append(f"{t('task', 'tâche')} {i}: {field}")
    if missing:
        print(t("✋ Some blanks are still empty: ", "✋ Il reste des blancs à remplir : ") + ", ".join(missing))
        return False
    print(t("✅ Your crew is complete. Let's go!", "✅ Ton équipe est complète. C'est parti !"))
    return True
