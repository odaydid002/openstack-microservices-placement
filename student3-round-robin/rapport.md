# Rapport étudiant 3 — Algorithme Round Robin

## 1. Présentation

L'algorithme Round Robin parcourt les Workers de façon circulaire. Chaque affectation avance le pointeur vers le Worker suivant, tout en vérifiant que le candidat dispose de suffisamment de CPU et de RAM.

## 2. Résultat des affectations

| Microservice | Tenant | Worker | CPU demandé | RAM demandée |
|---|---|---|---:|---:|
| auth | A | worker1 | 2 | 2 Go |
| products | B | worker2 | 3 | 4 Go |
| payment | A | worker3 | 2 | 3 Go |
| notification | C | worker1 | 1 | 2 Go |
| reservation | B | worker2 | 2 | 3 Go |

Tous les microservices ont été placés : aucun service n'est resté non affecté.

## 3. Ressources finales

| Worker | CPU total | CPU utilisé | CPU restant | RAM totale | RAM utilisée | RAM restante |
|---|---:|---:|---:|---:|---:|---:|
| worker1 | 4 | 3 | 1 | 8 Go | 4 Go | 4 Go |
| worker2 | 8 | 5 | 3 | 16 Go | 7 Go | 9 Go |
| worker3 | 4 | 2 | 2 | 8 Go | 3 Go | 5 Go |

## 4. Indicateurs

- Services placés : 5
- Services non placés : 0
- Workers utilisés : 3
- CPU alloué : 10 sur 16, soit 62,50 %
- RAM allouée : 14 sur 32 Go, soit 43,75 %
- Temps de décision enregistré : 0,0455 ms

## 5. Analyse

Round Robin distribue les affectations sur les trois Workers. Aucun Worker n'est saturé et la charge est plus équilibrée que avec First Fit. Cette méthode convient particulièrement lorsque l'objectif est de répartir régulièrement les nouveaux services.

## 6. Déploiement

Les affectations peuvent être déployées sous forme de conteneurs Docker locaux avec `nginx:alpine` :

- `auth` → `worker1` → port 8081
- `products` → `worker2` → port 8082
- `payment` → `worker3` → port 8083
- `notification` → `worker1` → port 8084
- `reservation` → `worker2` → port 8085

## 7. Fichiers associés

- Algorithme : `round_robin.py`
- Déploiement : `deploy.py`
- Agent : `agent.py`
- Résultat : `results/round_robin_results.json`
