import json
import time
from pathlib import Path
from typing import TypedDict

from common.dataset import MICROSERVICES, WORKERS
from common.metrics import calculate_metrics


class EtatWorker(TypedDict):
    name: str
    total_cpu: int
    total_ram: int
    used_cpu: int
    used_ram: int
    remaining_cpu: int
    remaining_ram: int


class Affectation(TypedDict):
    service: str
    tenant: str
    worker: str
    cpu: int
    ram: int


def creer_inventaire() -> list[EtatWorker]:
    inventaire: list[EtatWorker] = []

    for spec in WORKERS:
        inventaire.append(EtatWorker(
            name=spec.name,
            total_cpu=spec.total_cpu,
            total_ram=spec.total_ram,
            used_cpu=0,
            used_ram=0,
            remaining_cpu=spec.total_cpu,
            remaining_ram=spec.total_ram,
        ))

    return inventaire


def calculer_cout(machine: EtatWorker, cpu_demande: int, ram_demandee: int) -> float:
    cpu_apres = machine["total_cpu"] - machine["used_cpu"] - cpu_demande
    ram_apres = machine["total_ram"] - machine["used_ram"] - ram_demandee

    retour_cpu = cpu_apres / machine["total_cpu"]
    retour_ram = ram_apres / machine["total_ram"]

    return retour_cpu + retour_ram


def choisir_cible(inventaire: list[EtatWorker], cpu_demande: int, ram_demandee: int):
    candidats: list[tuple[float, EtatWorker]] = []

    for machine in inventaire:
        cpu_disponible = machine["total_cpu"] - machine["used_cpu"]
        ram_disponible = machine["total_ram"] - machine["used_ram"]

        if cpu_disponible >= cpu_demande and ram_disponible >= ram_demandee:
            cout = calculer_cout(machine, cpu_demande, ram_demandee)
            candidats.append((cout, machine))

    if not candidats:
        return None

    return min(candidats, key=lambda candidat: candidat[0])[1]


def run_best_fit() -> dict:
    inventaire = creer_inventaire()
    affectations: list[Affectation] = []
    rejets: list[str] = []

    horodatage = time.perf_counter()

    for microservice in MICROSERVICES:
        destination = choisir_cible(
            inventaire,
            microservice.cpu,
            microservice.ram,
        )

        if destination is None:
            rejets.append(microservice.name)
            continue

        destination["used_cpu"] += microservice.cpu
        destination["used_ram"] += microservice.ram
        destination["remaining_cpu"] = destination["total_cpu"] - destination["used_cpu"]
        destination["remaining_ram"] = destination["total_ram"] - destination["used_ram"]

        affectations.append(Affectation(
            service=microservice.name,
            tenant=microservice.tenant,
            worker=destination["name"],
            cpu=microservice.cpu,
            ram=microservice.ram,
        ))

    temps_ms = (time.perf_counter() - horodatage) * 1000

    mesures = calculate_metrics(affectations, rejets, inventaire)
    mesures["execution_time_ms"] = round(temps_ms, 4)

    return {
        "algorithm": "Best Fit",
        "assignments": affectations,
        "unplaced": rejets,
        "workers": inventaire,
        "metrics": mesures,
    }


def presenter_rapport(data: dict) -> None:
    print("\n========================================")
    print("  Placement de type Best Fit")
    print("========================================")

    print("\nListe des affectations")
    for affectation in data["assignments"]:
        print(
            f"* {affectation['service']}"
            f"  | locataire={affectation['tenant']}"
            f"  | worker={affectation['worker']}"
            f"  | demande={affectation['cpu']} CPU/{affectation['ram']} Go"
        )

    print("\nBilan des ressources")
    for noeud in data["workers"]:
        libre_cpu = noeud["total_cpu"] - noeud["used_cpu"]
        libre_ram = noeud["total_ram"] - noeud["used_ram"]

        print(
            f"{noeud['name']:8}  "
            f"CPU {noeud['used_cpu']:2}/{noeud['total_cpu']} "
            f"— RAM {noeud['used_ram']:2}/{noeud['total_ram']} Go  "
            f"[libre: {libre_cpu} CPU, {libre_ram} Go RAM]"
        )

    print("\nIndicateurs de performance")
    for cle, valeur in data["metrics"].items():
        print(f"  - {cle}: {valeur}")

    rejetes = data["unplaced"]
    print("\nAucun emplacement disponible pour :", rejetes if rejetes else "aucun service")


def sauvegarder(data: dict) -> Path:
    chemin = Path(__file__).parent / "results" / "best_fit_results.json"
    chemin.parent.mkdir(parents=True, exist_ok=True)

    contenu = json.dumps(data, ensure_ascii=False, indent=4)
    chemin.write_text(contenu, encoding="utf-8")

    return chemin


def main() -> None:
    data = run_best_fit()
    presenter_rapport(data)

    fichier = sauvegarder(data)
    print(f"\nRapport enregistré dans {fichier}")


if __name__ == "__main__":
    main()
