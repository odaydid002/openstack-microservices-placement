# Rapport étudiant 2 — Algorithme Best Fit

## 1. Présentation

Le programme Best Fit évalue tous les Workers capables d'héberger chaque microservice. Il calcule une valeur de placement puis choisit le Worker ayant le coût minimal.

## 2. Résultat des affectations

| Microservice | Tenant | Worker | CPU demandé | RAM demandée |
|---|---|---|---:|---:|
| auth | A | worker1 | 2 | 2 Go |
| products | B | worker3 | 3 | 4 Go |
| payment | A | worker1 | 2 | 3 Go |
| notification | C | worker3 | 1 | 2 Go |
| reservation | B | worker2 | 2 | 3 Go |

Tous les microservices ont été placés : aucun service n'est resté non affecté.

## 3. Ressources finales

| Worker | CPU total | CPU utilisé | CPU restant | RAM totale | RAM utilisée | RAM restante |
|---|---:|---:|---:|---:|---:|---:|
| worker1 | 4 | 4 | 0 | 8 Go | 5 Go | 3 Go |
| worker2 | 8 | 2 | 6 | 16 Go | 3 Go | 13 Go |
| worker3 | 4 | 4 | 0 | 8 Go | 6 Go | 2 Go |

## 4. Indicateurs

- Services placés : 5
- Services non placés : 0
- Workers utilisés : 3
- CPU alloué : 10 sur 16, soit 62,50 %
- RAM allouée : 14 sur 32 Go, soit 43,75 %
- Temps de décision enregistré : 0,0941 ms

## 5. Analyse

Best Fit utilise les trois Workers. Cette stratégie recherche le meilleur ajustement entre les demandes et les ressources disponibles. Dans ce jeu de données, `worker1` et `worker3` sont entièrement utilisés en CPU, tandis que `worker2` conserve une grande partie de ses ressources.

## 6. Déploiement

Les affectations peuvent être déployées sous forme de conteneurs Docker locaux avec `nginx:alpine` :

- `auth` → `worker1` → port 8081
- `products` → `worker3` → port 8082
- `payment` → `worker1` → port 8083
- `notification` → `worker3` → port 8084
- `reservation` → `worker2` → port 8085

## 7. Fichiers associés

- Algorithme : `best_fit.py`
- Déploiement : `deploy.py`
- Résultat : `results/best_fit_results.json`
