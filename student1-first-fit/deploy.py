import json
import subprocess
from pathlib import Path


BASE_DIR = Path(__file__).parent
RESULT_FILE = BASE_DIR / "results" / "first_fit_results.json"
OUTPUT_FILE = BASE_DIR / "results" / "deployment_results.json"

IMAGE = "nginx:alpine"

# Each service gets a different local port.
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


def deploy_services():
    if not RESULT_FILE.exists():
        raise FileNotFoundError(
            "Résultats First Fit introuvables. Exécutez d'abord l'algorithme First Fit."
        )

    # Read the placement decisions.
    with open(RESULT_FILE, "r", encoding="utf-8") as file:
        placement_data = json.load(file)

    # Verify Docker is available.
    run_command(["docker", "info"])

    deployment_results = []

    for assignment in placement_data["assignments"]:
        service = assignment["service"]
        worker = assignment["worker"]
        tenant = assignment["tenant"]

        container_name = f"tp-{service}"
        host_port = PORTS[service]

        print(f"\nDéploiement de {service} sur le Worker simulé {worker}...")

        # Remove an older container with the same name, if present.
        subprocess.run(
            ["docker", "rm", "-f", container_name],
            capture_output=True,
            text=True
        )

        # Launch the Nginx container.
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


if __name__ == "__main__":
    try:
        deploy_services()
    except (FileNotFoundError, subprocess.CalledProcessError) as error:
        print(f"\nÉchec du déploiement : {error}")

        if isinstance(error, subprocess.CalledProcessError):
            print(error.stderr)
