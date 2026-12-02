# Rapport final — Placement de microservices

## 1. Objectif

Ce projet compare trois algorithmes de placement de microservices dans une infrastructure simulée composée de trois Workers :

- `worker1` : 4 CPU, 8 Go RAM
- `worker2` : 8 CPU, 16 Go RAM
- `worker3` : 4 CPU, 8 Go RAM

Les ressources totales disponibles sont de 16 CPU et 32 Go de RAM. Les cinq microservices ont été placés à partir d'un jeu de données commun.

## 2. Résultats communs

Les trois algorithmes placent les cinq microservices demandés. Aucun service n'est rejeté.

| Indicateur | Valeur |
|---|---:|
| Services demandés | 5 |
| Services placés | 5 |
| Services non placés | 0 |
| CPU alloué | 10 / 16 |
| RAM allouée | 14 / 32 Go |
| Utilisation CPU globale | 62,50 % |
| Utilisation RAM globale | 43,75 % |

## 3. Résultats par algorithme

### 3.1 First Fit

First Fit sélectionne le premier Worker capable d'héberger le microservice.

| Service | Tenant | Worker |
|---|---|---|
| auth | A | worker1 |
| products | B | worker2 |
| payment | A | worker1 |
| notification | C | worker2 |
| reservation | B | worker2 |

Ressources finales :

| Worker | CPU utilisé | RAM utilisée | CPU restant | RAM restante |
|---|---:|---:|---:|---:|
| worker1 | 4 / 4 | 5 / 8 Go | 0 | 3 Go |
| worker2 | 6 / 8 | 9 / 16 Go | 2 | 7 Go |
| worker3 | 0 / 4 | 0 / 8 Go | 4 | 8 Go |

First Fit utilise seulement deux Workers. Son temps de décision enregistré est de 0,0393 ms.

### 3.2 Best Fit

Best Fit calcule un coût de placement pour chaque Worker admissible puis sélectionne celui ayant le coût minimal.

| Service | Tenant | Worker |
|---|---|---|
| auth | A | worker1 |
| products | B | worker3 |
| payment | A | worker1 |
| notification | C | worker3 |
| reservation | B | worker2 |

Ressources finales :

| Worker | CPU utilisé | RAM utilisée | CPU restant | RAM restante |
|---|---:|---:|---:|---:|
| worker1 | 4 / 4 | 5 / 8 Go | 0 | 3 Go |
| worker2 | 2 / 8 | 3 / 16 Go | 6 | 13 Go |
| worker3 | 4 / 4 | 6 / 8 Go | 0 | 2 Go |

Best Fit utilise les trois Workers. Son temps de décision enregistré est de 0,0941 ms.

### 3.3 Round Robin

Round Robin parcourt les Workers de manière circulaire tout en vérifiant les contraintes CPU et RAM.

| Service | Tenant | Worker |
|---|---|---|
| auth | A | worker1 |
| products | B | worker2 |
| payment | A | worker3 |
| notification | C | worker1 |
| reservation | B | worker2 |

Ressources finales :

| Worker | CPU utilisé | RAM utilisée | CPU restant | RAM restante |
|---|---:|---:|---:|---:|
| worker1 | 3 / 4 | 4 / 8 Go | 1 | 4 Go |
| worker2 | 5 / 8 | 7 / 16 Go | 3 | 9 Go |
| worker3 | 2 / 4 | 3 / 8 Go | 2 | 5 Go |

Round Robin utilise les trois Workers. Son temps de décision enregistré est de 0,0455 ms.

## 4. Comparaison

| Algorithme | Placés | Non placés | Workers utilisés | CPU utilisé | RAM utilisée | Temps enregistré |
|---|---:|---:|---:|---:|---:|---:|
| First Fit | 5 | 0 | 2 | 62,50 % | 43,75 % | 0,0393 ms |
| Best Fit | 5 | 0 | 3 | 62,50 % | 43,75 % | 0,0941 ms |
| Round Robin | 5 | 0 | 3 | 62,50 % | 43,75 % | 0,0455 ms |

### Analyse

- Les trois algorithmes réussissent tous les placements.
- Les taux d'utilisation globale sont identiques car les demandes totales sont identiques.
- First Fit utilise le moins de Workers : deux sur trois.
- Best Fit répartit les ressources sur trois Workers, mais occupe complètement `worker1` et `worker3`.
- Round Robin offre la répartition la plus équilibrée : aucun Worker n'est saturé.
- Les temps affichés sont indicatifs et varient selon l'environnement d'exécution.

## 5. Choix recommandé

Round Robin est le choix le plus équilibré pour cet ensemble de données, car il répartit les charges entre les trois Workers tout en satisfaisant toutes les contraintes.

Si l'objectif principal est de réduire le nombre de Workers actifs, First Fit est préférable pour ce jeu de données. Son taux d'utilisation globale reste identique, mais `worker3` n'est pas utilisé.

## 6. Déploiement Docker

Chaque microservice placé peut être représenté par un conteneur `nginx:alpine` exécuté localement. Les ports simulés sont les suivants :

| Microservice | Worker simulé possible | Port |
|---|---|---:|
| auth | worker1 | 8081 |
| products | worker2 ou worker3 | 8082 |
| payment | worker1 ou worker3 | 8083 |
| notification | worker1 ou worker2 ou worker3 | 8084 |
| reservation | worker2 | 8085 |

Les conteneurs Docker sont déployés sur un moteur Docker local unique. Les affectations aux Workers sont donc simulées et associées aux conteneurs par des labels Docker.

## 7. Limites

- Les Workers représentent des machines logiques, pas des machines virtuelles indépendantes.
- Tous les conteneurs s'exécutent sur la même machine Docker.
- Les temps d'exécution ne constituent pas une mesure de performance totalement stable.
- Le jeu de données contient seulement cinq microservices et trois Workers.

## 8. Conclusion

Le projet démontre l'utilisation de First Fit, Best Fit et Round Robin sur un même jeu de données. Tous les services sont correctement placés et les résultats sont enregistrés dans des fichiers JSON normalisés contenant les affectations, les ressources utilisées, les ressources restantes et les métriques globales.
