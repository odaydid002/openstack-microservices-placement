import json
import subprocess
from pathlib import Path

# ==========================================
# CONFIGURATION DES WORKERS
# ==========================================

workers = {
    "worker1": "IP_WORKER1",
    "worker2": "IP_WORKER2",
    "worker3": "IP_WORKER3"
}

username = "ubuntu"
key_file = "cle-openstack.pem"

BASE_DIR = Path(__file__).parent
RESULT_FILE = BASE_DIR / "results" / "best_fit_results.json"
OUTPUT_FILE = BASE_DIR / "results" / "deployment_results.json"

IMAGE = "nginx:alpine"

PORTS = {
    "auth": 8081,
    "products": 8082,
    "payment": 8083,
    "notification": 8084,
    "reservation": 8085,
}


def run_command(command):
    return subprocess.run(
        command,
        capture_output=True,
        text=True,
        check=True
    )


def deploy_service(service, worker):
    ip = workers[worker]
    container_name = service["name"]

    remote_command = (
        f"sudo docker rm -f {container_name} "
        f">/dev/null 2>&1 || true; "
        f"sudo docker run -d "
        f"--name {container_name} "
        f"nginx:alpine"
    )

    ssh_command = [
        "ssh",
        "-i", key_file,
        "-o", "StrictHostKeyChecking=accept-new",
        f"{username}@{ip}",
        remote_command
    ]

    print("\n================================")
    print("Service :", container_name)
    print("Worker :", worker)
    print("IP :", ip)
    print("================================")

    result = subprocess.run(
        ssh_command,
        capture_output=True,
        text=True
    )

    if result.returncode == 0:
        print("Déploiement réussi")
        print(result.stdout)
    else:
        print("Erreur de déploiement")
        print(result.stderr)


def deploy_services():
    if not RESULT_FILE.exists():
        raise FileNotFoundError(
            "Résultats Best Fit introuvables. Exécutez d'abord l'algorithme Best Fit."
        )

    with open(RESULT_FILE, "r", encoding="utf-8") as file:
        placement_data = json.load(file)

    run_command(["docker", "info"])

    deployment_results = []

    for assignment in placement_data["assignments"]:
        service = assignment["service"]
        worker = assignment["worker"]
        tenant = assignment["tenant"]

        container_name = f"tp-{service}"
        host_port = PORTS[service]

        print(f"\nDéploiement de {service} sur le Worker simulé {worker}...")

        subprocess.run(
            ["docker", "rm", "-f", container_name],
            capture_output=True,
            text=True
        )

        result = run_command([
            "docker", "run",
            "--detach",
            "--name", container_name,
            "--label", f"placement.service={service}",
            "--label", f"placement.worker={worker}",
            "--label", f"placement.tenant={tenant}",
            "--publish", f"127.0.0.1:{host_port}:80",
            IMAGE
        ])

        container_id = result.stdout.strip()

        deployment_results.append({
            "service": service,
            "tenant": tenant,
            "simulated_worker": worker,
            "container_name": container_name,
            "container_id": container_id,
            "image": IMAGE,
            "port": host_port,
            "url": f"http://localhost:{host_port}",
            "status": "lancé"
        })

        print(f"  Conteneur : {container_name}")
        print(f"  Worker : {worker}")
        print(f"  URL : http://localhost:{host_port}")

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
        json.dump(deployment_results, file, indent=4, ensure_ascii=False)

    print("\n========== RÉSUMÉ DU DÉPLOIEMENT ==========")
    print(f"Conteneurs lancés : {len(deployment_results)}")
    print(f"Résultats enregistrés dans : {OUTPUT_FILE}")


# ==========================================
# PROGRAMME PRINCIPAL
# ==========================================

if __name__ == "__main__":
    try:
        deploy_services()
    except (FileNotFoundError, subprocess.CalledProcessError) as error:
        print(f"\nÉchec du déploiement : {error}")

        if isinstance(error, subprocess.CalledProcessError):
            print(error.stderr)
