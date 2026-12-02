import json
import time
from dataclasses import dataclass
from pathlib import Path

from common.dataset import MICROSERVICES, WORKERS
from common.metrics import calculate_metrics


@dataclass
class RessourceWorker:
    identifiant: str
    cpu_initial: int
    ram_initiale: int
    cpu_consomme: int = 0
    ram_consomme: int = 0

    @property
    def cpu_disponible(self) -> int:
        return self.cpu_initial - self.cpu_consomme

    @property
    def ram_disponible(self) -> int:
        return self.ram_initiale - self.ram_consomme

    def peut_hoster(self, cpu: int, ram: int) -> bool:
        return self.cpu_disponible >= cpu and self.ram_disponible >= ram

    def reserver(self, cpu: int, ram: int) -> None:
        self.cpu_consomme += cpu
        self.ram_consomme += ram

    def exporter(self) -> dict:
        return {
            "name": self.identifiant,
            "total_cpu": self.cpu_initial,
            "total_ram": self.ram_initiale,
            "used_cpu": self.cpu_consomme,
            "used_ram": self.ram_consomme,
            "remaining_cpu": self.cpu_disponible,
            "remaining_ram": self.ram_disponible,
        }


def construire_workers() -> list[RessourceWorker]:
    return [
        RessourceWorker(
            identifiant=specification.name,
            cpu_initial=specification.total_cpu,
            ram_initiale=specification.total_ram,
        )
        for specification in WORKERS
    ]


def placer_round_robin() -> dict:
    workers = construire_workers()
    affectations = []
    non_places = []
    prochain_worker = 0

    demarrage = time.perf_counter()

    for service in MICROSERVICES:
        candidat = None

        # Recherche circulaire à partir du curseur courant.
        for decalage in range(len(workers)):
            indice = (prochain_worker + decalage) % len(workers)
            worker = workers[indice]

            if worker.peut_hoster(service.cpu, service.ram):
                candidat = (indice, worker)
                break

        if candidat is None:
            non_places.append(service.name)
            continue

        indice_selectionne, worker_selectionne = candidat
        worker_selectionne.reserver(service.cpu, service.ram)

        affectations.append({
            "service": service.name,
            "tenant": service.tenant,
            "worker": worker_selectionne.identifiant,
            "cpu": service.cpu,
            "ram": service.ram,
        })

        # Après une affectation, le prochain service commence après ce Worker.
        prochain_worker = (indice_selectionne + 1) % len(workers)

    duree_decision_ms = (time.perf_counter() - demarrage) * 1000

    workers_exportes = [worker.exporter() for worker in workers]
    mesures = calculate_metrics(affectations, non_places, workers_exportes)
    mesures["execution_time_ms"] = round(duree_decision_ms, 4)

    return {
        "algorithm": "Round Robin",
        "assignments": affectations,
        "unplaced": non_places,
        "workers": workers_exportes,
        "metrics": mesures,
    }


def afficher_distribution(resultat: dict) -> None:
    print("\n================================================")
    print("  ROUND ROBIN — DISTRIBUTION CIRCULAIRE")
    print("================================================")

    if not resultat["assignments"]:
        print("\nAucune affectation n'a pu être réalisée.")
    else:
        print("\nOrdre d'affectation :")
        for rang, affectation in enumerate(resultat["assignments"], start=1):
            print(
                f"{rang:>2}. {affectation['service']:<13} "
                f"Tenant {affectation['tenant']}  "
                f"→ {affectation['worker']} "
                f"[{affectation['cpu']} CPU / {affectation['ram']} Go RAM]"
            )

    print("\nConsommation finale par Worker :")
    for worker in resultat["workers"]:
        cpu_restant = worker["total_cpu"] - worker["used_cpu"]
        ram_restante = worker["total_ram"] - worker["used_ram"]

        print(
            f"  {worker['name']:<8} "
            f"CPU {worker['used_cpu']}/{worker['total_cpu']} "
            f"| RAM {worker['used_ram']}/{worker['total_ram']} Go "
            f"| Disponible : {cpu_restant} CPU / {ram_restante} Go"
        )

    print("\nIndicateurs globaux :")
    for etiquette, valeur in resultat["metrics"].items():
        print(f"  {etiquette:<28} {valeur}")

    if resultat["unplaced"]:
        print("\nServices non affectés : " + ", ".join(resultat["unplaced"]))
    else:
        print("\nTous les services ont été affectés.")


def sauvegarder(resultat: dict) -> Path:
    dossier = Path(__file__).resolve().parent / "results"
    dossier.mkdir(parents=True, exist_ok=True)

    fichier = dossier / "round_robin_results.json"
    fichier.write_text(
        json.dumps(resultat, ensure_ascii=False, indent=4),
        encoding="utf-8",
    )
    return fichier


def main() -> None:
    resultat = placer_round_robin()
    afficher_distribution(resultat)

    fichier = sauvegarder(resultat)
    print(f"\nRésultat enregistré : {fichier}")


if __name__ == "__main__":
    main()
