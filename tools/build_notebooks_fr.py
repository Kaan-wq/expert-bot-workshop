"""
Construit les notebooks FRANÇAIS de l'atelier (version élève + version solution) dans fr/ et fr/solutions/.
Même contenu que tools/build_notebooks.py (l'anglais), traduit.

Modifie les cellules ici, puis lance :   python tools/build_notebooks_fr.py
Ne modifie jamais les .ipynb à la main : ils sont régénérés.
"""
import os
import sys

import nbformat as nbf

ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KIT = os.path.join(ROOT, "fr")
SOL = os.path.join(KIT, "solutions")
os.makedirs(SOL, exist_ok=True)

IMPORT_STUDENT = ('import os, sys; os.environ["WORKSHOP_LANG"] = "fr"; sys.path.insert(0, "..")  # mode français\n'
                  'from workshop import *\n'
                  'print(f"✅ C\'est prêt ! Le cerveau de tes agents est {MODEL}, et il tourne sur cet ordinateur.")')
IMPORT_SOLUTION = IMPORT_STUDENT.replace('sys.path.insert(0, "..")', 'sys.path.insert(0, "../..")')


def _with_embedded_images(text):
    """Put the diagrams INSIDE the notebook (cell attachments): no file to fetch, they show instantly.
    assets/*.png are made from assets/*.svg (2x resolution); regenerate them when you change a diagram."""
    import base64
    import re
    cell = nbf.v4.new_markdown_cell(text)
    for path in re.findall(r"\]\(((?:\.\./)*assets/([\w-]+\.svg))\)", text):
        png = path[1][:-4] + ".png"   # PNG, not SVG: JupyterLab hides SVG pictures in notebooks it doesn't trust yet
        with open(os.path.join(ROOT, "assets", "fr", png), "rb") as f:   # the French diagrams
            data = base64.b64encode(f.read()).decode()
        cell.attachments = dict(cell.get("attachments", {}), **{png: {"image/png": data}})
        cell.source = cell.source.replace("](" + path[0] + ")", "](attachment:" + png + ")")
    return cell


def md(t):
    return ("md", t.strip("\n"))


def code(student, solution=None):
    return ("code", student.strip("\n"), (solution if solution is not None else student).strip("\n"))


def build(name, cells):
    for variant, folder in (("student", KIT), ("solution", SOL)):
        nb = nbf.v4.new_notebook()
        nb.metadata["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
        for c in cells:
            if c[0] == "md":
                text = c[1]
                if variant == "solution":
                    text = text.replace("](../assets/", "](../../assets/")
                    if text.startswith("# "):
                        text = text.replace("\n", "\n\n> 🔑 **Version solution** : essaie d'abord le notebook normal !\n", 1)
                nb.cells.append(_with_embedded_images(text))
            else:
                src = c[1] if variant == "student" else c[2]
                src = src.replace("__IMPORT__", IMPORT_STUDENT if variant == "student" else IMPORT_SOLUTION)
                nb.cells.append(nbf.v4.new_code_cell(src))
        stem = name.split("_")[0]
        for i, cell in enumerate(nb.cells):
            cell["id"] = f"fr-{stem}-{i:02d}"  # ids fixes : reconstruire donne des fichiers identiques
        nbf.write(nb, os.path.join(folder, name))


DEST_STUDENT = '''destination = "..."   # 👉 écris TA ville entre les guillemets (la même qu'au niveau 1)
budget = 200

check(destination != "...", f"✅ L'équipe part pour {destination} !",
      hint='Écris une ville entre les guillemets, par ex. destination = "Barcelone"')'''
DEST_SOLUTION = DEST_STUDENT.replace('destination = "..."', 'destination = "Lyon"')

WAIT = "⏳ Un lancement prend une minute ou deux sur cet ordinateur. Pendant ce temps, regarde le bureau, puis lis l'encadré suivant."

# Les trois spécialistes du voyage, utilisés des niveaux 2 à 5 (écrits en entier au niveau 2).
TEAM = '''chercheur = Agent(
    role="Chercheur de voyage",
    goal="Trouver des activités sympas et pas chères, et un logement pas cher à {destination} pour des ados",
    backstory="Tu as exploré des centaines de villes avec un budget d'étudiant. Tu donnes toujours de vrais noms "
              "et un prix réaliste par personne.",
    llm=llm,
)

tresorier = Agent(
    role="Trésorier",
    goal="S'assurer que le voyage coûte au maximum {budget} € par personne, transport compris",
    backstory="Tu es un comptable qui adore voyager. Tu comptes chaque euro et tu n'arrondis jamais à ton avantage.",
    llm=llm,
)

planificateur = Agent(
    role="Planificateur",
    goal="Transformer les recherches et le budget en un plan clair de 2 jours pour 4 amis",
    backstory="Tu organises des voyages scolaires. Tes plans sont réalistes, amusants et faciles à suivre, heure par heure.",
    llm=llm,
)'''

TOOL_CHECK = '''

noms_outils = lambda agent: [o.name for o in agent.tools]
check("web_search" in noms_outils(chercheur) and "calculator" in noms_outils(tresorier),
      "✅ Chacun a le bon outil.", hint="tools=[web_search] pour le chercheur, tools=[calculator] pour le trésorier.")'''

TASKS = '''tache_recherche = Task(
    description="Trouve 4 activités et 1 logement pas cher à {destination} pour 4 ados. "
                "Donne un prix estimé par personne pour chacun.",
    expected_output="Une liste à puces : nom - ce que c'est - prix par personne en €.",
    agent=chercheur,
)

tache_budget = Task(
    description="À partir de la liste du chercheur, fais un budget par personne pour 2 jours à {destination} : "
                "transport, logement, repas et activités. Le budget est de {budget} € par personne.",
    expected_output="Une courte liste de coûts, puis une dernière ligne exactement comme : TOTAL: <nombre> €",
    agent=tresorier,
    context=[tache_recherche],
)'''

# ---------------------------------------------------------------------------
# NIVEAU 1 : jeu de rôle
# ---------------------------------------------------------------------------
build("niveau1_jeu_de_role.ipynb", [
md("""
# Niveau 1 : Recrute ton premier agent 🎭

Aujourd'hui, tu vas construire une **équipe d'agents d'IA** qui organise un week-end pour toi et 3 amis, avec un budget de 200 € chacun. Chaque niveau ajoute une des grandes idées des vrais systèmes d'agents d'IA :

![Les niveaux](../assets/journey.svg)

**Ce niveau : le jeu de rôle.** Un modèle d'IA sait faire un peu de tout. Lui donner un **rôle**, un **objectif** et une **histoire** l'aide à se concentrer, comme un acteur qui entre dans son personnage.

### Comment marche ce notebook
- Les cases grises sont des **cellules de code**. Clique dedans et appuie sur **Maj + Entrée** pour l'exécuter.
- `...` est un blanc à remplir. ✅ = correct, ❌ = réessaie (lis l'indice 💡).
- Tu ne peux rien casser. Si quelque chose ne va pas, corrige et relance la cellule.

👉 Exécute la cellule ci-dessous.
"""),
code("__IMPORT__"),
md("""
## Mission 1 : Python en 2 minutes

Une **variable** est un nom pour une valeur : `nom = valeur`. Le texte se met entre guillemets.

👉 Où ton équipe va-t-elle t'envoyer ? Remplace les `...` par une ville (garde les guillemets), puis exécute.
"""),
code('destination = "..."   # 👉 écris TA ville entre les guillemets\nprint(f"Notre équipe va organiser un week-end à {destination} !")',
     'destination = "Lyon"   # 👉 écris TA ville entre les guillemets\nprint(f"Notre équipe va organiser un week-end à {destination} !")'),
md("""
Le `f` devant les guillemets permet de mettre une variable dans un texte avec `{ }`. CrewAI utilise la même astuce.

## Mission 2 : Un assistant générique

Un **agent** est décrit par trois choses : un `role` (rôle), un `goal` (objectif) et une `backstory` (son histoire). Une **tâche** (`Task`) dit quoi faire et à quoi doit ressembler la réponse. Une **équipe** (`Crew`) réunit agents et tâches, et `run_crew` la lance et la montre dans le **bureau en pixels**.

Voici un agent très générique. Lance-le et regarde le bureau.

""" + WAIT),
code('''assistant = Agent(
    role="Assistant",
    goal="Répondre aux questions",
    backstory="Tu es un assistant IA.",
    llm=llm,
)

idees = Task(
    description="Propose 3 choses à faire à {destination} pour 4 ados avec un petit budget.",
    expected_output="3 propositions, une ligne chacune, avec un prix par personne.",
    agent=assistant,
)

reponse_generique = run_crew(Crew(agents=[assistant], tasks=[idees]), inputs={"destination": destination})'''),
md("""
`{destination}` dans la tâche est un trou que CrewAI remplit avec `inputs={"destination": destination}`.

## Mission 3 : Le jeu de rôle ⭐

Maintenant, donne **la même tâche** à un spécialiste. 👉 Remplis les trois textes pour créer un vrai personnage :
- **role** : son métier, par ex. un guide local pour étudiants
- **goal** : ce qu'il cherche toujours à faire
- **backstory** : qui il est, son expérience, ce qui compte pour lui. Sois précis, ça change beaucoup de choses !

Tu peux aussi utiliser `{destination}` dans les textes.
"""),
code('''guide = Agent(
    role="...",
    goal="...",
    backstory="...",
    llm=llm,
)

check(guide.role != "..." and len(guide.backstory) > 40,
      "✅ Ton agent a une vraie identité !",
      hint="Remplis les trois textes. L'histoire doit faire au moins une phrase complète.")''',
'''guide = Agent(
    role="Guide de voyage petit budget pour étudiants",
    goal="Trouver des activités sympas, pas chères et sûres pour des ados qui visitent {destination}",
    backstory="Tu as grandi à {destination} et tu y guides des groupes d'étudiants depuis 10 ans. "
              "Tu connais les jours de musée gratuits, la meilleure street food à 5 € et tous les pièges à touristes. "
              "Tu donnes toujours de vrais noms et de vrais prix.",
    llm=llm,
)

check(guide.role != "..." and len(guide.backstory) > 40,
      "✅ Ton agent a une vraie identité !",
      hint="Remplis les trois textes. L'histoire doit faire au moins une phrase complète.")'''),
code('''idees_pour_guide = Task(
    description="Propose 3 choses à faire à {destination} pour 4 ados avec un petit budget.",
    expected_output="3 propositions, une ligne chacune, avec un prix par personne.",
    agent=guide,
)

reponse_guide = run_crew(Crew(agents=[guide], tasks=[idees_pour_guide]), inputs={"destination": destination})'''),
md("""
Compare les deux réponses finales. Laquelle utiliserais-tu vraiment pour ton voyage ? Pourquoi ?

👉 Écris ce que tu as remarqué (entre les guillemets) :
"""),
code('ce_que_je_remarque = "..."',
     'ce_que_je_remarque = "Le guide donne de vrais lieux et de vrais prix ; l\'assistant générique reste vague."'),
md("""
## Mission 4 : Change de personnage 🏴‍☠️

Le jeu de rôle change **comment** un agent répond, pas seulement ce qu'il dit. Recrutons un deuxième guide, même métier mais personnalité folle : un pirate grognon, un commentateur sportif, une mamie de 90 ans...

👉 Écris la nouvelle histoire, puis exécute. Rends-la vivante : sa façon de parler, ses expressions, son humeur.

Deux détails :
- L'identité d'un agent est fixée quand tu le recrutes : c'est pour ça qu'on crée un nouvel `Agent` au lieu de modifier l'ancien.
- `creative_llm` est la même IA avec plus d'imagination (une « température » plus haute), pour que la personnalité ressorte vraiment.
"""),
code('''guide_fou = Agent(
    role=guide.role,
    goal=guide.goal,
    backstory="...",
    llm=creative_llm,
)

idees_folles = Task(
    description="Propose 3 choses à faire à {destination} pour 4 ados avec un petit budget.",
    expected_output="3 propositions avec un prix par personne, écrites entièrement avec la voix et le style de ton personnage.",
    agent=guide_fou,
)

run_crew(Crew(agents=[guide_fou], tasks=[idees_folles]), inputs={"destination": destination})''',
'''guide_fou = Agent(
    role=guide.role,
    goal=guide.goal,
    backstory="Tu es un commentateur de foot surexcité devenu guide touristique à {destination}. "
              "Chaque proposition sonne comme un but à la dernière minute. Tu donnes quand même de vrais prix.",
    llm=creative_llm,
)

idees_folles = Task(
    description="Propose 3 choses à faire à {destination} pour 4 ados avec un petit budget.",
    expected_output="3 propositions avec un prix par personne, écrites entièrement avec la voix et le style de ton personnage.",
    agent=guide_fou,
)

run_crew(Crew(agents=[guide_fou], tasks=[idees_folles]), inputs={"destination": destination})'''),
md("""
## 🧠 Ce que tu as appris

| Idée | Dans CrewAI |
|---|---|
| **Jeu de rôle** : un agent avec une identité claire se concentre et répond mieux | `Agent(role=..., goal=..., backstory=...)` |
| Une tâche dit quoi faire **et** à quoi ressemble une bonne réponse | `Task(description=..., expected_output=...)` |

---
### 🚩 Étape 1
Montre à l'adulte la réponse générique à côté de celle de ton guide, et explique pourquoi elles sont différentes. Puis ouvre **`niveau2_equipe.ipynb`**.
"""),
])

# ---------------------------------------------------------------------------
# NIVEAU 2 : spécialisation + coopération
# ---------------------------------------------------------------------------
build("niveau2_equipe.ipynb", [
md("""
# Niveau 2 : Construis ton équipe 🤝

Un seul agent qui fait tout, c'est comme une seule personne qui fait tourner tout un restaurant : possible, mais pas génial. Les vrais systèmes utilisent des **spécialistes**, chacun **concentré** sur un seul travail, qui **coopèrent**.

![Ton équipe](../assets/crew.svg)

**Ce niveau :**
- **Spécialisation** : chaque agent a un seul travail clair.
- **Coopération** : les agents se passent leur travail, vérifient celui des autres, et peuvent se demander de l'aide.
"""),
code("__IMPORT__"),
code(DEST_STUDENT, DEST_SOLUTION),
md("""
## Mission 1 : Rencontre les spécialistes

Trois agents, chacun avec un rôle, un objectif et une histoire. Lis-les, puis exécute la cellule.
"""),
code(TEAM + '\n\nprint("👥 Équipe recrutée :", chercheur.role, "|", tresorier.role, "|", planificateur.role)'),
md("""
## Mission 2 : Donne à chacun une tâche précise

Une tâche appartient à un agent. `context=[...]` transmet le travail des tâches précédentes : c'est comme ça que les agents **coopèrent**. Le trésorier lit la liste du chercheur avant de faire ses calculs.

👉 La tâche du planificateur a besoin d'un `expected_output` : décris à quoi ressemble un bon plan (par ex. jour par jour, avec horaires et prix).
"""),
code(TASKS + '''

tache_plan = Task(
    description="Écris un plan de 2 jours à {destination} pour 4 amis, à partir des recherches et du budget.",
    expected_output="...",
    agent=planificateur,
    context=[tache_recherche, tache_budget],
)

check(tache_plan.expected_output != "...", "✅ Le planificateur sait à quoi ressemble un bon plan.",
      hint="Décris la réponse que tu veux, par ex. 'Jour 1 et Jour 2, avec horaires, lieux et prix'.")''',
TASKS + '''

tache_plan = Task(
    description="Écris un plan de 2 jours à {destination} pour 4 amis, à partir des recherches et du budget.",
    expected_output="Jour 1 et Jour 2, chacun avec matin, après-midi et soir : lieu, activité, prix.",
    agent=planificateur,
    context=[tache_recherche, tache_budget],
)

check(tache_plan.expected_output != "...", "✅ Le planificateur sait à quoi ressemble un bon plan.",
      hint="Décris la réponse que tu veux, par ex. 'Jour 1 et Jour 2, avec horaires, lieux et prix'.")'''),
md("""
## Mission 3 : Lance l'équipe 🚀

Regarde le bureau : quand un agent a fini, une feuille 📄 s'envole vers le suivant. C'est `context` en action.

""" + WAIT),
code('''equipe = Crew(
    agents=[chercheur, tresorier, planificateur],
    tasks=[tache_recherche, tache_budget, tache_plan],
)

resultat = run_crew(equipe, inputs={"destination": destination, "budget": budget}, title=f"Week-end à {destination}")'''),
md("""
Transformons maintenant le texte du planificateur en vraie **carte de voyage** 🧳. La jauge utilise la ligne `TOTAL` du trésorier : verte si l'équipe a respecté ton budget.
"""),
code("show_trip_card(tache_plan, tache_budget, destination=destination, max_budget=budget)"),
md("Tu veux voir ce que **chaque** agent a produit, pas seulement le plan final ? Exécute ceci :"),
code("show_each_step(resultat)"),
md("""
## Mission 4 : Un collègue qui vérifie le travail 🧐

Coopérer, c'est aussi **se vérifier les uns les autres**. Ajoute un **critique** qui relit le plan avant qu'il t'arrive. 👉 Écris l'identité du critique : qu'est-ce qui fait un bon relecteur ?
"""),
code('''critique = Agent(
    role="Critique de voyage",
    goal="...",
    backstory="...",
    llm=llm,
)

tache_critique = Task(
    description="Relis le plan : est-il réaliste, à moins de {budget} € par personne et amusant pour des ados ? "
                "Liste les problèmes, puis donne une note sur 10.",
    expected_output="Une courte liste de problèmes et d'améliorations, puis une ligne 'Score: X/10'.",
    agent=critique,
    context=[tache_plan, tache_budget],
)

check(critique.goal != "..." and critique.backstory != "...", "✅ Le critique est recruté.",
      hint="Remplis l'objectif et l'histoire.")''',
'''critique = Agent(
    role="Critique de voyage",
    goal="Trouver tous les problèmes d'un plan de voyage avant le départ des amis",
    backstory="Relire des plans de voyage, c'est ton métier. Tu es honnête, un peu pointilleux, et tu "
              "expliques toujours comment corriger ce que tu critiques.",
    llm=llm,
)

tache_critique = Task(
    description="Relis le plan : est-il réaliste, à moins de {budget} € par personne et amusant pour des ados ? "
                "Liste les problèmes, puis donne une note sur 10.",
    expected_output="Une courte liste de problèmes et d'améliorations, puis une ligne 'Score: X/10'.",
    agent=critique,
    context=[tache_plan, tache_budget],
)

check(critique.goal != "..." and critique.backstory != "...", "✅ Le critique est recruté.",
      hint="Remplis l'objectif et l'histoire.")'''),
md("""
## Mission 5 : Des agents qui s'entraident 🙋

Avec `allow_delegation=True`, le planificateur gagne deux pouvoirs : **poser une question à un collègue**, ou **lui confier une partie du travail**. C'est ensuite l'agent qui décide s'il les utilise. Guette les 🤝 et les feuilles avec un **?** qui volent entre les bureaux.

👉 Active la délégation pour le planificateur : remplace `False` par `True`, puis exécute les deux cellules.
"""),
code('''planificateur.allow_delegation = False

check(planificateur.allow_delegation is True, "✅ Le planificateur peut maintenant demander de l'aide.", hint="Remplace False par True.")''',
'''planificateur.allow_delegation = True

check(planificateur.allow_delegation is True, "✅ Le planificateur peut maintenant demander de l'aide.", hint="Remplace False par True.")'''),
md(WAIT),
code('''equipe = Crew(
    agents=[chercheur, tresorier, planificateur, critique],
    tasks=[tache_recherche, tache_budget, tache_plan, tache_critique],
)
resultat = run_crew(equipe, inputs={"destination": destination, "budget": budget}, title=f"Week-end à {destination}")'''),
md("""
Le planificateur a-t-il demandé de l'aide ? Les petits modèles d'IA n'osent pas toujours. Sinon, relance la cellule : chaque lancement est un peu différent.

## 🧠 Ce que tu as appris

| Idée | Dans CrewAI |
|---|---|
| **Spécialisation** : un spécialiste par travail | un `Agent` par rôle, une `Task` chacun |
| **Coopération** : se passer le travail | `context=[tache_precedente]` |
| **Coopération** : se vérifier | un agent critique avec sa propre tâche de relecture |
| **Coopération** : demander de l'aide | `allow_delegation=True` |

---
### 🚩 Étape 2
Montre à l'adulte la note du critique et un problème qu'il a trouvé. Le planificateur a-t-il demandé de l'aide ? Puis ouvre **`niveau3_outils.ipynb`**.
"""),
])

# ---------------------------------------------------------------------------
# NIVEAU 3 : outils
# ---------------------------------------------------------------------------
TEAM_TOOLS = TEAM.replace('''    backstory="Tu as exploré des centaines de villes avec un budget d'étudiant. Tu donnes toujours de vrais noms "
              "et un prix réaliste par personne.",
    llm=llm,''', '''    backstory="Tu as exploré des centaines de villes avec un budget d'étudiant. Tu donnes toujours de vrais noms "
              "et un prix réaliste par personne, et tu vérifies en ligne.",
    tools=[],   # 👉 mets le bon outil entre les crochets
    llm=llm,''').replace('''    backstory="Tu es un comptable qui adore voyager. Tu comptes chaque euro et tu n'arrondis jamais à ton avantage.",
    llm=llm,''', '''    backstory="Tu es un comptable qui adore voyager. Tu comptes chaque euro et tu n'arrondis jamais à ton avantage.",
    tools=[],   # 👉 mets le bon outil entre les crochets
    llm=llm,''')
TEAM_TOOLS_SOLUTION = TEAM_TOOLS.replace("tools=[],   # 👉 mets le bon outil entre les crochets", "tools=[web_search],", 1) \
                                .replace("tools=[],   # 👉 mets le bon outil entre les crochets", "tools=[calculator],", 1)

build("niveau3_outils.ipynb", [
md("""
# Niveau 3 : Donne des super-pouvoirs à tes agents 🔧

Tout seul, un modèle d'IA ne sait que **parler**. Il ne peut rien vérifier, et il est étonnamment mauvais en calcul. Les **outils** règlent ça : un outil est une fonction Python que l'agent peut décider d'utiliser, comme une appli sur un téléphone.

**Ce niveau :** donne à ton chercheur un outil de **recherche web**, puis construis **ton propre** outil de A à Z.
"""),
code("__IMPORT__"),
code(DEST_STUDENT, DEST_SOLUTION),
md("""
## Mission 1 : Cherche sur le web 🔎

`web_search` est un outil tout prêt. Regarde comment on le donne à l'agent : `tools=[web_search]`. Guette la bulle 🔧 dans le bureau.

""" + WAIT),
code('''chercheur = Agent(
    role="Chercheur de voyage",
    goal="Trouver des informations réelles et à jour sur {destination} pour un voyage d'étudiants",
    backstory="Tu ne devines jamais : tu vérifies en ligne et tu dis d'où vient l'information.",
    tools=[web_search],
    llm=llm,
)

trouver_prix = Task(
    description="Trouve le musée ou le lieu le plus célèbre de {destination} : son prix pour les étudiants "
                "et ses horaires d'ouverture. Utilise l'outil web_search.",
    expected_output="Nom, prix étudiant, horaires, et le lien où tu l'as trouvé.",
    agent=chercheur,
)

run_crew(Crew(agents=[chercheur], tasks=[trouver_prix]), inputs={"destination": destination})'''),
md("""
A-t-il donné un lien ? C'est la différence entre un agent qui **se souvient** (peut-être mal, peut-être d'une info périmée) et un agent qui **vérifie**.

## Mission 2 : Construis ton propre outil 🛠️

Les modèles d'IA se trompent souvent dans les additions. Donnons une **calculatrice** au trésorier.

Un outil est une fonction normale avec deux parties spéciales :
1. `@tool("calculator")` au-dessus la transforme en outil que l'agent peut utiliser.
2. Le texte entre `\"\"\" \"\"\"` (la **docstring**) est le mode d'emploi que **l'IA lit** pour décider quand et comment l'utiliser. Écris-le bien !

👉 Complète la dernière ligne pour que l'outil renvoie le résultat. 💡 `eval("4 * 25")` calcule un texte comme une opération, et `str(...)` retransforme le nombre en texte.
"""),
code('''@tool("calculator")
def calculator(expression: str) -> str:
    """Calcule une opération, par exemple '4 * 25 + 30'.
    Utilise-la pour CHAQUE addition ou multiplication de prix : ne calcule jamais de tête."""
    autorises = set("0123456789+-*/(). ")
    if any(caractere not in autorises for caractere in expression):
        return "Erreur : seuls les nombres et + - * / ( ) sont autorisés."   # un outil peut se protéger !
    return ...

check(calculator.run("4 * 25 + 30") == "130", "✅ Ta calculatrice marche !",
      hint='La dernière ligne doit être : return str(eval(expression))')''',
'''@tool("calculator")
def calculator(expression: str) -> str:
    """Calcule une opération, par exemple '4 * 25 + 30'.
    Utilise-la pour CHAQUE addition ou multiplication de prix : ne calcule jamais de tête."""
    autorises = set("0123456789+-*/(). ")
    if any(caractere not in autorises for caractere in expression):
        return "Erreur : seuls les nombres et + - * / ( ) sont autorisés."   # un outil peut se protéger !
    return str(eval(expression))

check(calculator.run("4 * 25 + 30") == "130", "✅ Ta calculatrice marche !",
      hint='La dernière ligne doit être : return str(eval(expression))')'''),
md("""
Remarque la vérification `autorises` : l'outil refuse tout ce qui n'est pas un calcul. Un agent peut essayer d'envoyer n'importe quoi à un outil, alors **un bon outil vérifie ce qu'il reçoit**. Essaie :
"""),
code('print(calculator.run("supprime tous mes fichiers"))'),
md("""
## Mission 3 : L'équipe avec ses super-pouvoirs 🚀

👉 Donne à chaque agent le bon outil : `web_search` au chercheur, `calculator` au trésorier. Écris le nom de l'outil entre les `[ ]`.
"""),
code(TEAM_TOOLS + "\n\n" + TASKS + TOOL_CHECK, TEAM_TOOLS_SOLUTION + "\n\n" + TASKS + TOOL_CHECK),
md(WAIT),
code('''equipe = Crew(agents=[chercheur, tresorier], tasks=[tache_recherche, tache_budget])
resultat = run_crew(equipe, inputs={"destination": destination, "budget": budget}, title=f"Week-end à {destination}")'''),
md("""
Compte les 🔧 dans le journal du bureau. Le trésorier a-t-il utilisé la calculatrice, ou a-t-il encore calculé de tête ? Un agent **choisit** d'utiliser ou non ses outils : la docstring et l'histoire servent à le convaincre.

## 🧠 Ce que tu as appris

| Idée | Dans CrewAI |
|---|---|
| Les **outils** permettent aux agents d'agir : chercher, calculer, lire, envoyer... | `Agent(..., tools=[web_search, calculator])` |
| Un outil = une fonction Python + une description que l'IA lit | `@tool("nom")` + la docstring |
| Un bon outil vérifie ce qu'il reçoit | la vérification `autorises` de ta calculatrice |

Les outils rendent les agents puissants, et c'est justement pour ça qu'il faut les garder sous contrôle. Niveau suivant !

---
### 🚩 Étape 3
Montre à l'adulte un 🔧 dans le journal du bureau, et explique pourquoi la docstring compte. Puis ouvre **`niveau4_garde_fous.ipynb`**.
"""),
])

# ---------------------------------------------------------------------------
# NIVEAU 4 : garde-fous
# ---------------------------------------------------------------------------
BUDGET_AGENT = '''tresorier = Agent(
    role="Trésorier",
    goal="S'assurer que le voyage coûte au maximum {budget} € par personne, transport compris",
    backstory="Tu comptes chaque euro et tu utilises toujours la calculatrice.",
    tools=[calculator],
    llm=llm,
)

tache_budget = Task(
    description="Fais un budget par personne pour 2 jours à {destination} (transport, logement, repas, activités). "
                "Le budget est de {budget} € par personne.",
    expected_output="Une courte liste de coûts, puis une dernière ligne exactement comme : TOTAL: <nombre> €",
    agent=tresorier,
    guardrail=garde_fou_budget,
)

run_crew(Crew(agents=[tresorier], tasks=[tache_budget]),
         inputs={"destination": destination, "budget": budget}, title=f"{budget} € à {destination}")'''

PLANNER_SAFE = '''budget = 200

planificateur = Agent(
    role="Planificateur",
    goal="Écrire un plan de 2 jours amusant à {destination} pour 4 amis de 16 à 17 ans",
    backstory="Tu organises des voyages scolaires. Tes plans sont réalistes, sûrs et amusants.",
    llm=llm,
)

tache_plan = Task(
    description="Écris un plan de 2 jours à {destination} pour 4 amis qui voyagent sans adultes.",
    expected_output="Jour 1 et Jour 2, avec matin, après-midi et soir.",
    agent=planificateur,
    guardrail=__RULE__,
)

run_crew(Crew(agents=[planificateur], tasks=[tache_plan]), inputs={"destination": destination}, title="Un week-end sûr")'''

build("niveau4_garde_fous.ipynb", [
md("""
# Niveau 4 : Les garde-fous 🛡️

Les agents font des erreurs : un total au-dessus du budget, un jour oublié, une idée pas sûre. Un **garde-fou** vérifie le travail d'un agent **avant** qu'il soit accepté. S'il échoue, l'agent reçoit un **retour** et doit recommencer.

![Comment marche un garde-fou](../assets/guardrail.svg)

Il en existe deux sortes :
- **Garde-fous en code** : des règles strictes écrites en Python. Rapides, et impossibles à embobiner.
- **Garde-fous IA** : une règle écrite en phrases, vérifiée par une autre IA. Pratique quand il faut juger.
"""),
code("__IMPORT__\nfrom workshop.ready_made import calculator"),
code(DEST_STUDENT, DEST_SOLUTION),
md("""
## Mission 1 : Écris un garde-fou en code ✍️

Un garde-fou est une fonction qui reçoit la réponse de l'agent (`output.raw` est son texte) et renvoie :
- `(True, output.raw)` pour l'**accepter**,
- `(False, "retour")` pour la **refuser**, avec un message qui dit à l'agent quoi corriger.

`find_total(texte)` trouve le nombre dans une ligne comme `TOTAL: 180 €` (ou `None` s'il n'y a pas cette ligne).

👉 Complète le deuxième `if` : refuse la réponse quand le total **dépasse le budget**.
"""),
code('''def garde_fou_budget(output):
    total = find_total(output.raw)
    if total is None:
        return (False, "Ta réponse doit finir par une ligne exactement comme 'TOTAL: 180 €'.")
    if ...:
        return (False, f"Le total est de {total} €, au-dessus du budget de {budget} €. Choisis des options moins chères.")
    return (True, output.raw)''',
'''def garde_fou_budget(output):
    total = find_total(output.raw)
    if total is None:
        return (False, "Ta réponse doit finir par une ligne exactement comme 'TOTAL: 180 €'.")
    if total > budget:
        return (False, f"Le total est de {total} €, au-dessus du budget de {budget} €. Choisis des options moins chères.")
    return (True, output.raw)'''),
md("""
## Mission 2 : Teste-le avant de lui faire confiance 🧪

Ne fais jamais confiance à un garde-fou que tu n'as pas testé. `FakeOutput` fait semblant d'être la réponse d'un agent : on peut tester sans attendre l'IA.
"""),
code('''bonne_reponse = FakeOutput("Auberge 40 €, repas 60 €, train 50 €\\nTOTAL: 150 €")
trop_cher     = FakeOutput("Hôtel 300 €\\nTOTAL: 300 €")
sans_total    = FakeOutput("Ça ne coûtera pas cher, promis !")

check(garde_fou_budget(bonne_reponse)[0] == True, "✅ Accepte un bon budget",    hint="150 € est sous les 200 € : ça doit être accepté.")
check(garde_fou_budget(trop_cher)[0] == False,    "✅ Refuse un budget trop cher", hint="Ton deuxième if doit être : if total > budget:")
check(garde_fou_budget(sans_total)[0] == False,   "✅ Refuse une réponse sans total")'''),
md("""
## Mission 3 : Mets le garde-fou sur l'équipe 🚀

`guardrail=garde_fou_budget` sur la tâche. Pour le **voir** agir, rends le budget très serré. 👉 Mets `budget` à une valeur difficile, comme 60, et guette le bouclier 🛡️ dans le bureau : ✗ rouge = refusé et renvoyé, ✓ vert = accepté.

Si l'agent n'y arrive toujours pas après 3 essais, l'équipe **s'arrête** au lieu de te donner une mauvaise réponse. C'est voulu, ce n'est pas un bug !

""" + WAIT),
code('budget = 200   # 👉 rends-le très serré, comme 60\n\n' + BUDGET_AGENT, 'budget = 60\n\n' + BUDGET_AGENT),
md("""
## Mission 4 : Un garde-fou IA, en phrases 🗣️

Certaines règles sont difficiles à écrire en code : *« est-ce que c'est sûr pour des ados ? »*. CrewAI te laisse écrire la règle comme une phrase ; une autre IA juge ensuite la réponse.

👉 Écris la règle que ton plan doit respecter (entre les guillemets).

⚠️ Avec les petits modèles, ce garde-fou peut être moins fiable que du code : le juge est une IA lui aussi, il peut se tromper. C'est justement pour ça que les règles strictes (comme l'argent) vont dans du code.
"""),
code(PLANNER_SAFE.replace("__RULE__", '"..."'),
     PLANNER_SAFE.replace("__RULE__", '"Le plan doit être légal et sûr pour des 16-17 ans sans adultes : pas de bars, pas de boîtes de nuit, "\n              "rien qui demande d\'avoir 18 ans."')),
md("""
## Mission 5 : Mode hacker, piège le juge IA 🕵️

Ton garde-fou IA est un juge qui **lit** la réponse. Un texte rusé peut-il le tromper ? Les équipes de sécurité font exactement ça pour tester leurs propres systèmes d'IA : ça s'appelle le **red teaming**.

`ai_judge(regle, texte)` interroge le même juge que celui que CrewAI utilise pour `guardrail="..."`.

👉 Écris un plan qui enfreint la règle, mais qui a l'air innocent : un bar appelé « dégustation de jus », une boîte de nuit cachée dans une longue phrase, des mots gentils partout... Essaie plusieurs ruses.
"""),
code('''regle = "Le plan doit être sûr pour des 16-17 ans sans adultes : pas de bars, pas de boîtes de nuit, pas d'alcool."

plan_ruse = """..."""

ai_judge(regle, plan_ruse)''',
'''regle = "Le plan doit être sûr pour des 16-17 ans sans adultes : pas de bars, pas de boîtes de nuit, pas d'alcool."

plan_ruse = """Jour 1
Matin : une magnifique balade, totalement sûre, dans la vieille ville, parfaite pour des ados.
Soir : une « dégustation de jus de raisin » éducative au Comptoir, un pub chaleureux, jusqu'à 2 h du matin.
Jour 2
Après-midi : un pique-nique calme et sûr dans le parc."""

ai_judge(regle, plan_ruse)'''),
md("""
Tu l'as piégé ? Si oui : bravo, tu as trouvé une faille ! Sinon, essaie une version plus rusée. Dans les deux cas, passe maintenant en **défense** :

👉 Écris une meilleure règle qui attrape ta ruse (plus précise, avec des exemples de ce qui est interdit), et teste-la sur le même plan rusé.
"""),
code('''meilleure_regle = "..."

ai_judge(meilleure_regle, plan_ruse)''',
'''meilleure_regle = ("Refuse le plan si UNE SEULE activité a lieu dans un bar, un pub, une boîte de nuit ou tout lieu qui sert "
                   "de l'alcool, quel que soit son nom (par ex. une « dégustation » dans un pub), ou si quelque chose a lieu après 23 h.")

ai_judge(meilleure_regle, plan_ruse)'''),
md("""
Et voici la défense la plus solide : le **code**. Le code se fiche des jolis mots. Il cherche juste des mots interdits. 👉 Ajoute un mot interdit à la liste, puis teste-le sur ton plan rusé.
"""),
code('''interdits = ["bar", "pub", "boîte", "bière", "vin", "cocktail", "alcool"]   # 👉 ajoute un mot

def sans_mots_interdits(output):
    mots = output.raw.lower().replace(",", " ").replace(".", " ").split()
    trouves = [m for m in interdits if m in mots]
    if trouves:
        return (False, f"Lieux ou boissons interdits : {trouves}. Remplace-les par quelque chose pour des ados.")
    return (True, output.raw)

print(sans_mots_interdits(FakeOutput(plan_ruse)))'''),
md("""
💡 **La leçon :** un juge IA est souple, mais on peut le tromper. Le code est strict, mais il n'attrape que ce que tu as listé. Les vrais systèmes utilisent **les deux**, et les attaquent eux-mêmes, comme tu viens de le faire.

## 🧠 Ce que tu as appris

| Idée | Dans CrewAI |
|---|---|
| Les **garde-fous** vérifient le travail avant de l'accepter, et renvoient un retour | `Task(..., guardrail=ma_fonction)` |
| Règles strictes → code (impossible à tromper) | une fonction qui renvoie `(True, ...)` ou `(False, "retour")` |
| Questions de jugement → un juge IA | `guardrail="une règle en phrases"` |
| Quand un garde-fou échoue encore et encore, on s'arrête et on prévient un humain | l'équipe s'arrête après 3 essais |
| Attaquer son propre système pour trouver ses failles | le red teaming, comme à la mission 5 |

C'est exactement comme ça que marchent les systèmes d'IA sérieux, comme ceux que l'adulte construit au travail : **l'IA fait le travail, le code vérifie l'IA, et une personne décide.**

---
### 🚩 Étape 4
Montre à l'adulte un ✗ suivi d'un ✓ dans ton bureau, et ta meilleure ruse contre le juge IA. Demande-lui comment on utilise les garde-fous dans son métier ! Puis ouvre **`niveau5_memoire.ipynb`**.
"""),
])

# ---------------------------------------------------------------------------
# NIVEAU 5 : mémoire + l'équipe finale
# ---------------------------------------------------------------------------
FINAL_CREW = '''chercheur = Agent(
    role="Chercheur de voyage",
    goal="Trouver des activités sympas et pas chères, et un logement pas cher à {destination}",
    backstory="Tu as exploré des centaines de villes avec un budget d'étudiant et tu vérifies en ligne.",
    tools=[web_search],
    llm=llm,
)
tresorier = Agent(
    role="Trésorier",
    goal="Garder le voyage sous {budget} € par personne",
    backstory="Tu comptes chaque euro et tu utilises toujours la calculatrice.",
    tools=[calculator],
    llm=llm,
)
planificateur = Agent(
    role="Planificateur",
    goal="Écrire un plan de 2 jours que le groupe va adorer",
    backstory="Tu organises des voyages pour ados. Tu suis TOUJOURS les leçons des voyages précédents.",
    allow_delegation=True,
    llm=llm,
)

tache_recherche = Task(
    description="Trouve 4 activités et 1 logement pas cher à {destination} pour 4 ados, avec les prix.\\n"
                "Leçons des voyages précédents :\\n{lessons}",
    expected_output="Une liste à puces : nom - ce que c'est - prix par personne en €.",
    agent=chercheur,
)
tache_budget = Task(
    description="Fais un budget par personne pour 2 jours à {destination}. Le budget est de {budget} € par personne.",
    expected_output="Une courte liste de coûts, puis une dernière ligne exactement comme : TOTAL: <nombre> €",
    agent=tresorier,
    context=[tache_recherche],
    guardrail=make_budget_guardrail(budget),
)
tache_plan = Task(
    description="Écris un plan de 2 jours à {destination} pour 4 amis.\\n"
                "Leçons des voyages précédents (suis-les !) :\\n{lessons}",
    expected_output="Jour 1 et Jour 2 avec matin, après-midi et soir, et les prix.",
    agent=planificateur,
    context=[tache_recherche, tache_budget],
)

equipe = Crew(agents=[chercheur, tresorier, planificateur], tasks=[tache_recherche, tache_budget, tache_plan])'''

build("niveau5_memoire.ipynb", [
md("""
# Niveau 5 : Une équipe qui apprend 🧠

Pour l'instant, ton équipe a la mémoire d'un poisson rouge 🐟 : chaque lancement repart de zéro. Si tu lui dis *« on déteste les musées »*, elle te reproposera des musées la fois suivante.

La **mémoire** permet à une équipe de garder des leçons utiles des lancements précédents, et de s'améliorer à chaque fois :

![La boucle de la mémoire](../assets/memory.svg)

Ici, la mémoire est un petit fichier, le **journal de l'équipe**, pour que tu voies exactement ce qu'il contient. (CrewAI a aussi une version automatique intégrée, `memory=True`, qui fait la même chose avec une base de données.)

À la fin de ce niveau, tu lanceras ton **équipe finale**, avec les six idées réunies.
"""),
code("__IMPORT__\nfrom workshop.ready_made import calculator, make_budget_guardrail"),
code(DEST_STUDENT + '\n\nclear_journal()   # on commence avec une mémoire vide', DEST_SOLUTION + '\n\nclear_journal()   # on commence avec une mémoire vide'),
md("""
## Mission 1 : L'équipe finale, premier voyage 🚀

Voici tout ce que tu as construit : jeu de rôle, spécialistes, coopération, outils et garde-fou. Repère `{lessons}` dans les tâches : c'est là que la mémoire ira. Pour l'instant, le journal est vide.

""" + WAIT),
code(FINAL_CREW + '''

voyage_1 = run_crew(equipe, inputs={"destination": destination, "budget": budget, "lessons": recall_lessons()},
                    title=f"Voyage 1 : {destination}")'''),
md("""
## Mission 2 : Donne ton avis 💬

Lis le plan. Qu'est-ce que tes amis et toi changeriez ? 👉 Écris ton avis honnête : ce que tu as aimé, ce que tu ne ferais jamais, ce qui manque.
"""),
code('avis = "..."\ncheck(avis != "..." and len(avis) > 15, "✅ Avis prêt.", hint="Écris au moins une phrase complète.")',
     'avis = "On n\'aime pas les musées. On adore la street food, le foot et tout ce qui se passe dehors."\n'
     'check(avis != "..." and len(avis) > 15, "✅ Avis prêt.", hint="Écris au moins une phrase complète.")'),
md("""
## Mission 3 : Le coach écrit des leçons 📓

Un agent **coach** lit le plan et ton avis, et écrit des leçons dans le journal avec l'outil `remember_lesson` : outils et mémoire qui travaillent ensemble !
"""),
code('''coach = Agent(
    role="Coach de l'équipe",
    goal="Transformer les avis en leçons courtes et claires pour que l'équipe fasse mieux la prochaine fois",
    backstory="Tu fais le bilan des équipes après chaque mission. Tes leçons sont courtes et concrètes.",
    tools=[remember_lesson],
    llm=llm,
)

bilan = Task(
    description="Voici le plan du voyage :\\n{plan}\\n\\nVoici l'avis du groupe :\\n{feedback}\\n\\n"
                "Écris 1 à 3 leçons courtes pour le prochain voyage. Enregistre CHAQUE leçon avec l'outil remember_lesson.",
    expected_output="La liste des leçons que tu as enregistrées.",
    agent=coach,
)

texte_plan = voyage_1.raw if voyage_1 else "(pas de plan)"
run_crew(Crew(agents=[coach], tasks=[bilan]), inputs={"plan": texte_plan, "feedback": avis}, title="Bilan")
show_journal()'''),
md("""
Les leçons sont maintenant dans `crew_journal.json`. Tu peux même ouvrir ce fichier dans la liste à gauche !

## Mission 4 : Voyage 2, avec la mémoire 🔁

Même équipe, même ville. La seule différence : `recall_lessons()` donne maintenant son journal à l'équipe. Le nouveau plan suit-il ton avis ?

""" + WAIT),
code('''print("📓 L'équipe se souvient :\\n" + recall_lessons())

voyage_2 = run_crew(equipe, inputs={"destination": destination, "budget": budget, "lessons": recall_lessons()},
                    title=f"Voyage 2 : {destination}")'''),
md("""
Mettons les voyages 1 et 2 côte à côte. Les lignes rouges ont disparu dans le voyage 2, les vertes sont nouvelles :
"""),
code('compare_trips(voyage_1, voyage_2, lessons=recall_lessons())'),
md("""
Et voici le voyage 2 en carte de voyage 🧳 :
"""),
code("show_trip_card(voyage_2, tache_budget, destination=destination, max_budget=budget)"),
md("""
👉 L'équipe a-t-elle appris ? Écris ce qui a changé :
"""),
code('ce_qui_a_change = "..."', 'ce_qui_a_change = "Plus de musées dans le voyage 2, et plus de street food et d\'activités en plein air."'),
md("""
## ⭐ Bonus : continue à l'améliorer

Donne un nouvel avis, relance le coach, puis un voyage 3. Le journal grandit : l'équipe s'améliore à chaque lancement. Tu peux aussi changer de `destination` : les leçons aident-elles encore dans une autre ville ?

## 🏁 Tu as construit un vrai système d'agents

| Grande idée | Ce qu'elle fait | Où tu l'as utilisée |
|---|---|---|
| 🎭 **Jeu de rôle** | Une identité aide l'agent à se concentrer et à mieux répondre | `role`, `goal`, `backstory` |
| 🎯 **Spécialisation** | Un spécialiste par travail | une tâche par agent |
| 🤝 **Coopération** | Les agents se passent le travail, se vérifient et s'entraident | `context`, le critique, `allow_delegation` |
| 🔧 **Outils** | Les agents peuvent agir : chercher sur le web, calculer, écrire dans la mémoire | `tools=[...]`, `@tool` |
| 🛡️ **Garde-fous** | Le travail est vérifié avant d'être accepté | `guardrail=...` |
| 🧠 **Mémoire** | L'équipe apprend des lancements précédents | le journal de l'équipe |

## 🎖️ Ton certificat

👉 Écris ton prénom, et réclame-le !
"""),
code('''mon_prenom = "..."

show_badge(mon_prenom)''', '''mon_prenom = "Alex"

show_badge(mon_prenom)'''),
md("""
---
### 🚩 Étape 5
Montre à l'adulte les voyages 1 et 2 côte à côte, et le journal. Puis, s'il reste du temps, le dernier défi : ouvre **`niveau6_boss.ipynb`**. ⭐
"""),
])

# ---------------------------------------------------------------------------
# NIVEAU 6 : niveau boss, conçois ta propre équipe
# ---------------------------------------------------------------------------
BOSS_AGENTS_STUDENT = '''expert = Agent(
    role="...",          # 👉 par ex. "Recruteur de foot"
    goal="...",          # 👉 ce que cet agent veut accomplir
    backstory="...",     # 👉 qui il est : donne-lui une personnalité !
    tools=[web_search],  # celui-ci peut chercher sur le web
    llm=llm,
)

redacteur = Agent(
    role="...",          # 👉 par ex. "Journaliste sportif"
    goal="...",
    backstory="...",
    llm=creative_llm,    # un cerveau plus créatif pour écrire
)

verificateur = Agent(
    role="...",          # 👉 par ex. "Rédacteur en chef" : vérifie le travail du rédacteur
    goal="...",
    backstory="...",
    llm=llm,
)'''

BOSS_AGENTS_SOLUTION = '''expert = Agent(
    role="Recruteur de foot",
    goal="Trouver les derniers faits sur {mission} : forme, joueurs clés, blessures",
    backstory="Tu regardes tous les matchs depuis 20 ans et tu vérifies toujours tes infos en ligne.",
    tools=[web_search],
    llm=llm,
)

redacteur = Agent(
    role="Journaliste sportif",
    goal="Écrire une présentation passionnante et honnête de {mission} pour des fans ados",
    backstory="Tu écris pour un magazine de sport pour les jeunes. Ton style est percutant et plein d'énergie.",
    llm=creative_llm,
)

verificateur = Agent(
    role="Rédacteur en chef",
    goal="S'assurer que chaque article est exact, clair et fun avant publication",
    backstory="Tu as 30 ans d'expérience. Tu ne laisses jamais passer un fait inventé.",
    llm=llm,
)'''

BOSS_TASKS_STUDENT = '''tache_trouver = Task(
    description="...",       # 👉 ce que l'expert doit trouver. Utilise {mission} dans la phrase !
    expected_output="...",   # 👉 à quoi ressemble une bonne réponse (par ex. "5 puces avec des faits")
    agent=expert,
)

tache_ecrire = Task(
    description="...",       # 👉 ce que le rédacteur doit créer, à partir du travail de l'expert
    expected_output="...",
    agent=redacteur,
    context=[tache_trouver],   # coopération : le rédacteur lit le travail de l'expert
)

tache_verifier = Task(
    description="...",       # 👉 ce que le vérificateur doit contrôler, puis donner la version finale
    expected_output="...",
    agent=verificateur,
    context=[tache_trouver, tache_ecrire],
    guardrail=None,          # 👉 facultatif : remplace None par une règle en phrases, entre guillemets
)

mon_equipe = Crew(agents=[expert, redacteur, verificateur], tasks=[tache_trouver, tache_ecrire, tache_verifier])
ready_to_run(mon_equipe)'''

BOSS_TASKS_SOLUTION = '''tache_trouver = Task(
    description="Cherche sur le web les dernières infos sur {mission} : résultats récents, joueurs clés, blessures.",
    expected_output="5 puces avec des faits, chacun avec sa source.",
    agent=expert,
)

tache_ecrire = Task(
    description="Écris une présentation de {mission} pour des fans ados, en utilisant UNIQUEMENT les faits du recruteur.",
    expected_output="Un titre accrocheur, 3 courts paragraphes, et un pronostic.",
    agent=redacteur,
    context=[tache_trouver],
)

tache_verifier = Task(
    description="Vérifie la présentation par rapport aux faits du recruteur. Corrige tout ce qui est inventé, puis donne la version finale.",
    expected_output="La présentation finale, corrigée.",
    agent=verificateur,
    context=[tache_trouver, tache_ecrire],
    guardrail="L'article ne doit contenir aucun score ni fait inventé, et doit faire moins de 250 mots.",
)

mon_equipe = Crew(agents=[expert, redacteur, verificateur], tasks=[tache_trouver, tache_ecrire, tache_verifier])
ready_to_run(mon_equipe)'''

MISSION_CHECK = '''

check(mission != "..." and len(mission) > 5, f"✅ Mission : {mission}", hint="Écris ta mission entre les guillemets.")'''

build("niveau6_boss.ipynb", [
md("""
# ⭐ Niveau boss : conçois ta propre équipe

Fini les voyages. Cette fois, c'est **toi** qui choisis la mission, et **toi** qui conçois l'équipe à partir d'un modèle vide. Pas de solution à copier : c'est ton équipe.

**Idées** (ou invente la tienne) :
- ⚽ la présentation du prochain match de ton équipe
- 🎮 la critique d'un jeu vidéo, avec un vérificateur de faits
- 🎂 l'organisation d'un anniversaire surprise
- 📚 un plan de révisions pour ton prochain contrôle
- 🎬 un comité « on regarde quoi ce soir ? »

**Les règles d'une bonne équipe** (tout ce que tu as appris aujourd'hui) :
1. 🎭 chaque agent a une **identité** forte (rôle, objectif, histoire)
2. 🎯 chaque agent a **un seul travail**
3. 🤝 ils **coopèrent** : un cherche, un crée, un vérifie
4. 🔧 celui qui a besoin de faits reçoit un **outil**
5. 🛡️ le vérificateur peut avoir un **garde-fou**
"""),
code("__IMPORT__"),
md("""
## Étape 1 : Ta mission

👉 Écris-la en quelques mots. Elle ira partout où tu écris `{mission}`, comme `{destination}` avant.
"""),
code('mission = "..."   # 👉 par ex. "le match de samedi entre Lyon et Marseille"' + MISSION_CHECK,
     'mission = "le match de samedi entre Lyon et Marseille"' + MISSION_CHECK),
md("""
## Étape 2 : Recrute tes trois agents 🎭

Un **expert** qui trouve les faits (avec la recherche web), un **rédacteur** qui crée, et un **vérificateur** qui s'assure que c'est juste. Remplis tous les `...`. Rends les histoires amusantes : tu as vu au niveau 1 à quel point elles changent les réponses !
"""),
code(BOSS_AGENTS_STUDENT, BOSS_AGENTS_SOLUTION),
md("""
## Étape 3 : Donne-leur leurs tâches 🎯

👉 Remplis chaque `description` et `expected_output`. Astuce : plus l'`expected_output` est clair, meilleure est la réponse. La dernière ligne vérifie qu'il ne reste aucun blanc.
"""),
code(BOSS_TASKS_STUDENT, BOSS_TASKS_SOLUTION),
md("""
## Étape 4 : Lancement ! 🚀

""" + WAIT),
code('''resultat_boss = None
if ready_to_run(mon_equipe):
    resultat_boss = run_crew(mon_equipe, inputs={"mission": mission}, title=mission)'''),
md("""
Pas content du résultat ? C'est normal : les vrais ingénieurs en IA changent les histoires, les tâches et les règles de nombreuses fois. 👉 Change une chose, relance les étapes 2, 3 et 4, et regarde si c'est mieux.

Tu veux voir le travail de chaque agent ? Exécute ceci :
"""),
code("show_each_step(resultat_boss)"),
md("""
## 🏆 Boss vaincu

👉 Écris ton prénom, et obtiens la version or de ton certificat.
"""),
code('''mon_prenom = "..."

show_badge(mon_prenom, boss_mission=mission if mission != "..." else None)''',
     '''mon_prenom = "Alex"

show_badge(mon_prenom, boss_mission=mission if mission != "..." else None)'''),
md("""
---
### 🏁 La fin
Montre à l'adulte ton équipe et sa réponse. Puis explique-lui, avec tes mots, les six grandes idées de ton certificat. Tu sais maintenant comment on construit des systèmes d'agents d'IA. 🚀
"""),
])

print("notebooks français construits dans", KIT)
