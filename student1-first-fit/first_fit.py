from pathlib import Path
import json
import time

from common.dataset import MICROSERVICES, WORKERS
from common.metrics import calculate_metrics


# Parcours séquentiel des Workers pour le placement First Fit.
def initialiser_noeuds():
    noeuds = {}

    for specification in WORKERS:
        noeuds[specification.name] = {
            "name": specification.name,
            "total_cpu": specification.total_cpu,
            "total_ram": specification.total_ram,
            "used_cpu": 0,
            "used_ram": 0,
            "remaining_cpu": specification.total_cpu,
            "remaining_ram": specification.total_ram,
        }

    return noeuds


def rechercher_premier_emplacement(noeuds, microservice):
    for noeud in noeuds.values():
        cpu_libre = noeud["total_cpu"] - noeud["used_cpu"]
        ram_libre = noeud["total_ram"] - noeud["used_ram"]

        if cpu_libre >= microservice.cpu and ram_libre >= microservice.ram:
            return noeud

    return None


def executer_first_fit():
    noeuds = initialiser_noeuds()
    affectations = []
    services_sans_place = []

    debut = time.perf_counter()

    for microservice in MICROSERVICES:
        cible = rechercher_premier_emplacement(noeuds, microservice)

        if cible is None:
            services_sans_place.append(microservice.name)
            continue

        cible["used_cpu"] += microservice.cpu
        cible["used_ram"] += microservice.ram
        cible["remaining_cpu"] = cible["total_cpu"] - cible["used_cpu"]
        cible["remaining_ram"] = cible["total_ram"] - cible["used_ram"]

        affectations.append({
            "service": microservice.name,
            "tenant": microservice.tenant,
            "worker": cible["name"],
            "cpu": microservice.cpu,
            "ram": microservice.ram,
        })

    duree_ms = (time.perf_counter() - debut) * 1000
    liste_noeuds = list(noeuds.values())

    indicateurs = calculate_metrics(
        affectations,
        services_sans_place,
        liste_noeuds,
    )
    indicateurs["execution_time_ms"] = round(duree_ms, 4)

    return {
        "algorithm": "First Fit",
        "assignments": affectations,
        "unplaced": services_sans_place,
        "workers": liste_noeuds,
        "metrics": indicateurs,
    }


def afficher_resultats(rapport):
    print("\n### Algorithme First Fit — Rapport final ###")

    print("\nAffectations réalisées")
    for ligne in rapport["assignments"]:
        print(
            f"{ligne['service']} [{ligne['tenant']}] "
            f"=> {ligne['worker']} | "
            f"{ligne['cpu']} CPU, {ligne['ram']} Go RAM"
        )

    print("\nÉtat des machines")
    for machine in rapport["workers"]:
        cpu_restant = machine["total_cpu"] - machine["used_cpu"]
        ram_restante = machine["total_ram"] - machine["used_ram"]

        print(
            f"- {machine['name']} : "
            f"CPU utilisé {machine['used_cpu']}/{machine['total_cpu']} "
            f"(libre {cpu_restant}) ; "
            f"RAM utilisée {machine['used_ram']}/{machine['total_ram']} Go "
            f"(libre {ram_restante} Go)"
        )

    print("\nSynthèse")
    for nom, valeur in rapport["metrics"].items():
        print(f"{nom} = {valeur}")

    services_rejetes = rapport["unplaced"]
    print("\nServices sans affectation :", ", ".join(services_rejetes) if services_rejetes else "aucun")


def enregistrer_rapport(rapport):
    dossier = Path(__file__).resolve().parent / "results"
    dossier.mkdir(parents=True, exist_ok=True)

    destination = dossier / "first_fit_results.json"
    destination.write_text(
        json.dumps(rapport, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    print(f"\nFichier généré : {destination}")


def main():
    rapport = executer_first_fit()
    afficher_resultats(rapport)
    enregistrer_rapport(rapport)


if __name__ == "__main__":
    main()
