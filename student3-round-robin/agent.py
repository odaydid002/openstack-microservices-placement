import importlib
from pathlib import Path


NOM_MODULE_PLACEMENT = "student3-round-robin.round_robin"
NOM_MODULE_DEPLOIEMENT = "student3-round-robin.deploy"
DOSSIER_RESULTATS = Path(__file__).resolve().parent / "results"


def charger_module(nom_module: str):
    return importlib.import_module(nom_module)


def lancer_calcul() -> dict:
    module = charger_module(NOM_MODULE_PLACEMENT)
    resultat = module.placer_round_robin()

    DOSSIER_RESULTATS.mkdir(parents=True, exist_ok=True)
    module.sauvegarder(resultat)

    print("\n[Agent Round Robin] Calcul terminé")
    print(f"Services placés : {resultat['metrics']['services_placed']}")
    print(f"Services non placés : {resultat['metrics']['services_unplaced']}")
    print(f"Workers utilisés : {resultat['metrics']['workers_used']}")

    return resultat


def lancer_deploiement() -> list[dict]:
    module = charger_module(NOM_MODULE_DEPLOIEMENT)
    return module.deploy_services()


def menu_agent() -> None:
    print("\n========================================")
    print(" Agent autonome — Round Robin")
    print("========================================")
    print("1. Calculer la répartition")
    print("2. Déployer les affectations")
    print("3. Calculer puis déployer")
    print("4. Quitter")

    while True:
        choix = input("\nVotre choix : ").strip()

        if choix == "1":
            lancer_calcul()
        elif choix == "2":
            try:
                lancer_deploiement()
            except Exception as erreur:
                print(f"[Agent] Déploiement impossible : {erreur}")
        elif choix == "3":
            lancer_calcul()

            confirmation = input("Lancer le déploiement Docker ? (o/n) : ").strip().lower()
            if confirmation == "o":
                try:
                    lancer_deploiement()
                except Exception as erreur:
                    print(f"[Agent] Déploiement impossible : {erreur}")
            else:
                print("[Agent] Déploiement reporté.")
        elif choix == "4":
            print("[Agent] Fin de l'exécution.")
            break
        else:
            print("[Agent] Choix invalide. Sélectionnez 1, 2, 3 ou 4.")


if __name__ == "__main__":
    menu_agent()
