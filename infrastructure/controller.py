import importlib
import json
from pathlib import Path


RACINE_PROJET = Path(__file__).resolve().parent.parent

ALGORITHMES = {
    "first_fit": {
        "nom": "First Fit",
        "module_placement": "student1-first-fit.first_fit",
        "fonction_placement": "executer_first_fit",
        "module_deploiement": "student1-first-fit.deploy",
        "dossier_resultats": RACINE_PROJET / "student1-first-fit" / "results",
        "nom_fichier": "first_fit_results.json",
    },
    "best_fit": {
        "nom": "Best Fit",
        "module_placement": "student2-best-fit.best_fit",
        "fonction_placement": "run_best_fit",
        "module_deploiement": "student2-best-fit.deploy",
        "dossier_resultats": RACINE_PROJET / "student2-best-fit" / "results",
        "nom_fichier": "best_fit_results.json",
    },
    "round_robin": {
        "nom": "Round Robin",
        "module_placement": "student3-round-robin.round_robin",
        "fonction_placement": "placer_round_robin",
        "module_deploiement": "student3-round-robin.deploy",
        "dossier_resultats": RACINE_PROJET / "student3-round-robin" / "results",
        "nom_fichier": "round_robin_results.json",
    },
}


def fichier_resultat(cle_algorithme: str) -> Path:
    configuration = ALGORITHMES[cle_algorithme]
    return configuration["dossier_resultats"] / configuration["nom_fichier"]


def charger_module(nom_module: str):
    return importlib.import_module(nom_module)


def executer_algorithme(cle_algorithme: str) -> dict:
    configuration = ALGORITHMES[cle_algorithme]

    module = charger_module(configuration["module_placement"])
    fonction = getattr(module, configuration["fonction_placement"])
    resultat = fonction()

    configuration["dossier_resultats"].mkdir(parents=True, exist_ok=True)
    destination = fichier_resultat(cle_algorithme)

    destination.write_text(
        json.dumps(resultat, ensure_ascii=False, indent=4),
        encoding="utf-8",
    )

    afficher_resultat(configuration["nom"], resultat, destination)
    return resultat


def afficher_resultat(nom: str, resultat: dict, destination: Path) -> None:
    print(f"\n========== {nom.upper()} ==========")

    for affectation in resultat["assignments"]:
        print(
            f"{affectation['service']:15} -> {affectation['worker']} "
            f"(CPU {affectation['cpu']}, RAM {affectation['ram']} Go)"
        )

    if resultat["unplaced"]:
        print("\nServices non placés :", ", ".join(resultat["unplaced"]))
    else:
        print("\nServices non placés : aucun")

    print("\nIndicateurs :")
    for etiquette, valeur in resultat["metrics"].items():
        print(f"  {etiquette} : {valeur}")

    print(f"\nRésultat enregistré : {destination}")


def deployer_algorithme(cle_algorithme: str) -> list[dict]:
    destination = fichier_resultat(cle_algorithme)

    if not destination.exists():
        raise FileNotFoundError(
            f"Aucun placement {ALGORITHMES[cle_algorithme]['nom']} trouvé. "
            "Exécutez d'abord l'algorithme."
        )

    configuration = ALGORITHMES[cle_algorithme]
    module = charger_module(configuration["module_deploiement"])

    if not hasattr(module, "deploy_services"):
        raise AttributeError("La fonction deploy_services est introuvable.")

    return module.deploy_services()


def charger_resultat(cle_algorithme: str) -> dict:
    destination = fichier_resultat(cle_algorithme)

    if not destination.exists():
        raise FileNotFoundError(
            f"Résultat {ALGORITHMES[cle_algorithme]['nom']} introuvable : {destination}"
        )

    with destination.open("r", encoding="utf-8") as fichier:
        return json.load(fichier)


def comparer_algorithmes() -> None:
    print("\n========== COMPARAISON DES ALGORITHMES ==========")

    trouve = False

    for cle, configuration in ALGORITHMES.items():
        try:
            resultat = charger_resultat(cle)
            trouve = True
            mesures = resultat["metrics"]

            print(f"\n{configuration['nom']} :")
            print(f"  Placés : {mesures['services_placed']}")
            print(f"  Non placés : {mesures['services_unplaced']}")
            print(f"  Workers utilisés : {mesures['workers_used']}")
            print(f"  Utilisation CPU : {mesures['cpu_utilization_percent']} %")
            print(f"  Utilisation RAM : {mesures['ram_utilization_percent']} %")
            print(f"  Temps : {mesures.get('execution_time_ms', 0)} ms")

        except FileNotFoundError:
            print(f"\n{configuration['nom']} : aucun résultat disponible")

    if not trouve:
        print("\nAucun résultat disponible. Exécutez au moins un algorithme.")


def afficher_menu() -> None:
    print("\n========================================")
    print(" CONTRÔLEUR DE PLACEMENT DES MICROSERVICES")
    print("========================================")
    print("1. Exécuter First Fit")
    print("2. Exécuter Best Fit")
    print("3. Exécuter Round Robin")
    print("4. Déployer le résultat First Fit")
    print("5. Déployer le résultat Best Fit")
    print("6. Déployer le résultat Round Robin")
    print("7. Exécuter les trois algorithmes")
    print("8. Comparer les résultats")
    print("9. Quitter")


def demander_deploiement(cle_algorithme: str) -> None:
    reponse = input("\nLancer le déploiement Docker ? (o/n) : ").strip().lower()

    if reponse == "o":
        try:
            deployer_algorithme(cle_algorithme)
        except Exception as erreur:
            print(f"\nÉchec du déploiement : {erreur}")
    else:
        print("\nDéploiement annulé.")


def executer_tous() -> None:
    print("\nCalcul des trois placements...")

    for cle in ("first_fit", "best_fit", "round_robin"):
        try:
            executer_algorithme(cle)
        except Exception as erreur:
            print(f"\nErreur pour {ALGORITHMES[cle]['nom']} : {erreur}")

    comparer_algorithmes()


def start_controller() -> None:
    while True:
        afficher_menu()
        choix = input("\nVotre choix : ").strip()

        try:
            if choix == "1":
                executer_algorithme("first_fit")
                demander_deploiement("first_fit")

            elif choix == "2":
                executer_algorithme("best_fit")
                demander_deploiement("best_fit")

            elif choix == "3":
                executer_algorithme("round_robin")
                demander_deploiement("round_robin")

            elif choix == "4":
                deployer_algorithme("first_fit")

            elif choix == "5":
                deployer_algorithme("best_fit")

            elif choix == "6":
                deployer_algorithme("round_robin")

            elif choix == "7":
                executer_tous()

            elif choix == "8":
                comparer_algorithmes()

            elif choix == "9":
                print("\nContrôleur arrêté.")
                break

            else:
                print("\nChoix invalide. Sélectionnez une option de 1 à 9.")

        except Exception as erreur:
            print(f"\nOpération impossible : {erreur}")
