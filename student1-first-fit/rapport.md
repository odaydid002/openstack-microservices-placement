# Rapport étudiant 1 — Algorithme First Fit

## 1. Présentation

Le programme First Fit parcourt les Workers dans leur ordre défini et affecte chaque microservice au premier Worker disposant de suffisamment de CPU et de RAM.

## 2. Résultat des affectations

| Microservice | Tenant | Worker | CPU demandé | RAM demandée |
|---|---|---|---:|---:|
| auth | A | worker1 | 2 | 2 Go |
| products | B | worker2 | 3 | 4 Go |
| payment | A | worker1 | 2 | 3 Go |
| notification | C | worker2 | 1 | 2 Go |
| reservation | B | worker2 | 2 | 3 Go |

Tous les microservices ont été placés : aucun service n'est resté non affecté.

## 3. Ressources finales

| Worker | CPU total | CPU utilisé | CPU restant | RAM totale | RAM utilisée | RAM restante |
|---|---:|---:|---:|---:|---:|---:|
| worker1 | 4 | 4 | 0 | 8 Go | 5 Go | 3 Go |
| worker2 | 8 | 6 | 2 | 16 Go | 9 Go | 7 Go |
| worker3 | 4 | 0 | 4 | 8 Go | 0 Go | 8 Go |

## 4. Indicateurs

- Services placés : 5
- Services non placés : 0
- Workers utilisés : 2
- CPU alloué : 10 sur 16, soit 62,50 %
- RAM allouée : 14 sur 32 Go, soit 43,75 %
- Temps de décision enregistré : 0,0393 ms

## 5. Analyse

First Fit obtient une affectation correcte sans aucun échec de placement. Cette méthode est simple et rapide à exécuter. Cependant, elle utilise principalement les premiers Workers admissibles : `worker3` reste entièrement disponible.

## 6. Déploiement

Les affectations peuvent être déployées sous forme de conteneurs Docker locaux avec `nginx:alpine` :

- `auth` → `worker1` → port 8081
- `products` → `worker2` → port 8082
- `payment` → `worker1` → port 8083
- `notification` → `worker2` → port 8084
- `reservation` → `worker2` → port 8085

## 7. Fichiers associés

- Algorithme : `first_fit.py`
- Déploiement : `deploy.py`
- Résultat : `results/first_fit_results.json`
