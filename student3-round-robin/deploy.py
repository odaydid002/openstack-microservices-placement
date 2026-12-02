import json
import subprocess
from pathlib import Path


DOSSIER_ETUDIANT = Path(__file__).resolve().parent
RAPPORT_PLACEMENT = DOSSIER_ETUDIANT / "results" / "round_robin_results.json"
RAPPORT_DEPLOIEMENT = DOSSIER_ETUDIANT / "results" / "deployment_results.json"

IMAGE_NGINX = "nginx:alpine"
PORTS_LOCAUX = {
    "auth": 8081,
    "products": 8082,
    "payment": 8083,
    "notification": 8084,
    "reservation": 8085,
}


def executer(command: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(
        command,
        capture_output=True,
        text=True,
        check=True,
    )


def charger_affectations() -> dict:
    if not RAPPORT_PLACEMENT.exists():
        raise FileNotFoundError(
            "Le rapport Round Robin est absent. Lancez l'algorithme avant le déploiement."
        )

    with RAPPORT_PLACEMENT.open("r", encoding="utf-8") as fichier:
        return json.load(fichier)


def supprimer_ancien_conteneur(nom: str) -> None:
    subprocess.run(
        ["docker", "rm", "-f", nom],
        capture_output=True,
        text=True,
    )


def lancer_conteneur(service: dict) -> dict:
    nom_service = service["service"]
    worker = service["worker"]
    tenant = service["tenant"]

    nom_conteneur = f"rr-{nom_service}"
    port_hote = PORTS_LOCAUX[nom_service]

    supprimer_ancien_conteneur(nom_conteneur)

    processus = executer([
        "docker", "run",
        "--detach",
        "--name", nom_conteneur,
        "--label", f"placement.service={nom_service}",
        "--label", f"placement.worker={worker}",
        "--label", f"placement.tenant={tenant}",
        "--publish", f"127.0.0.1:{port_hote}:80",
        IMAGE_NGINX,
    ])

    return {
        "service": nom_service,
        "tenant": tenant,
        "simulated_worker": worker,
        "container_name": nom_conteneur,
        "container_id": processus.stdout.strip(),
        "image": IMAGE_NGINX,
        "port": port_hote,
        "url": f"http://localhost:{port_hote}",
        "status": "lancé",
    }


def deploy_services() -> list[dict]:
    rapport = charger_affectations()

    executer(["docker", "info"])

    resultats = []

    print("\n========== DÉPLOIEMENT ROUND ROBIN ==========")

    for affectation in rapport["assignments"]:
        print(
            f"\nDémarrage de {affectation['service']} "
            f"sur {affectation['worker']} (simulation)..."
        )

        resultat = lancer_conteneur(affectation)
        resultats.append(resultat)

        print(f"  Conteneur : {resultat['container_name']}")
        print(f"  Worker : {resultat['simulated_worker']}")
        print(f"  URL : {resultat['url']}")

    RAPPORT_DEPLOIEMENT.parent.mkdir(parents=True, exist_ok=True)
    RAPPORT_DEPLOIEMENT.write_text(
        json.dumps(resultats, ensure_ascii=False, indent=4),
        encoding="utf-8",
    )

    print("\n-----------------------------------------------")
    print(f"Conteneurs démarrés : {len(resultats)}")
    print(f"Rapport enregistré : {RAPPORT_DEPLOIEMENT}")

    return resultats


if __name__ == "__main__":
    try:
        deploy_services()
    except (FileNotFoundError, subprocess.CalledProcessError) as erreur:
        print(f"\nÉchec du déploiement : {erreur}")

        if isinstance(erreur, subprocess.CalledProcessError):
            print(erreur.stderr)
