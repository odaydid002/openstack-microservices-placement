
import time

# ==================================================
# 1. CAPACITES DES WORKERS
# ==================================================

servers = {
    "worker1": {"cpu": 4, "ram": 8},
    "worker2": {"cpu": 8, "ram": 16},
    "worker3": {"cpu": 4, "ram": 8}
}


# ==================================================
# 2. MICROSERVICES
# ==================================================

services = [
    {"name": "auth", "tenant": "A", "cpu": 2, "ram": 2},
    {"name": "products", "tenant": "B", "cpu": 3, "ram": 4},
    {"name": "payment", "tenant": "A", "cpu": 2, "ram": 3},
    {"name": "notification", "tenant": "C", "cpu": 1, "ram": 2},
    {"name": "reservation", "tenant": "B", "cpu": 2, "ram": 3}
]


# ==================================================
# 3. CALCUL DU SCORE BEST FIT
# ==================================================

def calculate_score(server_name, capacity, service, servers):

    cpu_after = capacity["cpu"] - service["cpu"]
    ram_after = capacity["ram"] - service["ram"]

    cpu_score = cpu_after / servers[server_name]["cpu"]
    ram_score = ram_after / servers[server_name]["ram"]

    score = cpu_score + ram_score

    return score


# ==================================================
# 4. ALGORITHME BEST FIT
# ==================================================

def best_fit(servers, services):

    # Copier les capacités
    remaining = {
        name: {
            "cpu": data["cpu"],
            "ram": data["ram"]
        }
        for name, data in servers.items()
    }

    placements = []
    unplaced = []

    # Parcourir les microservices
    for service in services:

        candidates = []

        print("\n----------------------------------")
        print("Service :", service["name"])
        print("CPU demandé :", service["cpu"])
        print("RAM demandée :", service["ram"], "Go")

        # Chercher tous les Workers admissibles
        for server_name, capacity in remaining.items():

            # Vérification CPU ET RAM
            if (
                capacity["cpu"] >= service["cpu"]
                and capacity["ram"] >= service["ram"]
            ):

                score = calculate_score(
                    server_name,
                    capacity,
                    service,
                    servers
                )

                candidates.append((score, server_name))

                print(
                    server_name,
                    "Score =",
                    round(score, 4)
                )

            else:

                print(
                    server_name,
                    "Non admissible"
                )

        # Aucun Worker admissible
        if not candidates:

            print("Service non placé :", service["name"])

            unplaced.append(service["name"])

            continue

        # Choisir le score minimum
        score, destination = min(candidates)

        print("Worker choisi :", destination)
        print("Meilleur score :", round(score, 4))

        # Mise à jour des ressources
        remaining[destination]["cpu"] -= service["cpu"]
        remaining[destination]["ram"] -= service["ram"]

        # Enregistrer le placement
        placements.append({
            "service": service["name"],
            "tenant": service["tenant"],
            "cpu": service["cpu"],
            "ram": service["ram"],
            "server": destination,
            "score": score
        })

    return placements, unplaced, remaining


# ==================================================
# 5. AFFICHAGE DES PLACEMENTS
# ==================================================

def display_placements(placements):

    print("\n======================================")
    print("PLACEMENTS BEST FIT")
    print("======================================")

    for placement in placements:

        print(
            f"{placement['service']:15} "
            f"Tenant={placement['tenant']} "
            f"Worker={placement['server']} "
            f"CPU={placement['cpu']} "
            f"RAM={placement['ram']} Go "
            f"Score={placement['score']:.4f}"
        )


# ==================================================
# 6. AFFICHAGE DES SERVICES NON PLACES
# ==================================================

def display_unplaced(unplaced):

    print("\n======================================")
    print("SERVICES NON PLACES")
    print("======================================")

    if len(unplaced) == 0:

        print("Aucun service non placé.")

    else:

        for service in unplaced:
            print(service)


# ==================================================
# 7. AFFICHAGE DES RESSOURCES RESTANTES
# ==================================================

def display_resources(servers, remaining):

    print("\n======================================")
    print("RESSOURCES RESTANTES")
    print("======================================")

    for server_name, capacity in remaining.items():

        print("\nWorker :", server_name)

        print(
            "CPU restant :",
            capacity["cpu"],
            "/",
            servers[server_name]["cpu"]
        )

        print(
            "RAM restante :",
            capacity["ram"],
            "/",
            servers[server_name]["ram"],
            "Go"
        )


# ==================================================
# 8. UTILISATION DES RESSOURCES
# ==================================================

def display_usage(servers, remaining):

    print("\n======================================")
    print("UTILISATION DES RESSOURCES")
    print("======================================")

    total_cpu = 0
    used_cpu_total = 0

    total_ram = 0
    used_ram_total = 0

    for server_name, capacity in remaining.items():

        cpu_total = servers[server_name]["cpu"]
        ram_total = servers[server_name]["ram"]

        cpu_used = cpu_total - capacity["cpu"]
        ram_used = ram_total - capacity["ram"]

        cpu_percentage = (cpu_used / cpu_total) * 100
        ram_percentage = (ram_used / ram_total) * 100

        total_cpu += cpu_total
        used_cpu_total += cpu_used

        total_ram += ram_total
        used_ram_total += ram_used

        print("\n", server_name)

        print(
            "CPU :",
            cpu_used,
            "/",
            cpu_total,
            f"({cpu_percentage:.2f}%)"
        )

        print(
            "RAM :",
            ram_used,
            "/",
            ram_total,
            f"Go ({ram_percentage:.2f}%)"
        )

    print("\n--- UTILISATION GLOBALE ---")

    print(
        "CPU global :",
        f"{(used_cpu_total / total_cpu) * 100:.2f}%"
    )

    print(
        "RAM globale :",
        f"{(used_ram_total / total_ram) * 100:.2f}%"
    )


# ==================================================
# 9. BILAN
# ==================================================

def display_summary(placements, unplaced, services):

    print("\n======================================")
    print("BILAN")
    print("======================================")

    print("Services demandés :", len(services))
    print("Services placés :", len(placements))
    print("Services non placés :", len(unplaced))

    workers_used = set()

    for placement in placements:
        workers_used.add(placement["server"])

    print("Workers utilisés :", len(workers_used))


# ==================================================
# 10. PROGRAMME PRINCIPAL
# ==================================================

if __name__ == "__main__":

    start_time = time.perf_counter()

    placements, unplaced, remaining = best_fit(
        servers,
        services
    )

    end_time = time.perf_counter()

    execution_time_ms = (end_time - start_time) * 1000

    display_placements(placements)

    display_unplaced(unplaced)

    display_resources(servers, remaining)

    display_usage(servers, remaining)

    display_summary(placements, unplaced, services)

    print("\nTemps de décision :")
    print(f"{execution_time_ms:.4f} ms")
