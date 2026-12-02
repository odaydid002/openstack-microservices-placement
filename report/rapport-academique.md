# Rapport final de projet
## Simulation et comparaison des algorithmes de placement de microservices dans un environnement conteneurisé

**Projet universitaire — Travail réalisé en équipe de trois étudiants**

---

## Résumé

Ce projet porte sur l'étude et la comparaison de trois algorithmes classiques de placement de microservices : **First Fit**, **Best Fit** et **Round Robin**. L'objectif est de déterminer comment affecter des microservices à des ressources de calcul hétérogènes tout en respectant les capacités disponibles en processeur (CPU) et en mémoire vive (RAM).

Une infrastructure logique composée de trois Workers est simulée à l'aide d'un programme Python. Les trois algorithmes utilisent exactement le même jeu de données et les mêmes règles de capacité. Les résultats sont enregistrés au format JSON et comparés à partir du nombre de services placés, du nombre de Workers utilisés, des taux d'utilisation CPU/RAM et du temps de décision mesuré.

Un déploiement de démonstration est également réalisé avec Docker : chaque microservice placé est représenté par un conteneur `nginx:alpine`. Les conteneurs tournent sur un seul moteur Docker local ; les Workers sont des machines logiques simulées et non des machines physiques ou virtuelles indépendantes.

Les essais montrent que les trois algorithmes placent les cinq microservices sans rejet. First Fit utilise deux Workers, tandis que Best Fit et Round Robin en utilisent trois. Round Robin fournit, pour ce jeu de données, la répartition la plus équilibrée entre les trois Workers.

## 1. Présentation générale du projet

### 1.1. Titre

**Simulation et comparaison des algorithmes de placement de microservices dans un environnement conteneurisé**

### 1.2. Contexte

Les applications modernes peuvent être organisées en microservices, c'est-à-dire en composants relativement autonomes qui assurent chacun une fonction précise. Ces composants doivent être exécutés sur des ressources informatiques disposant de capacités limitées : processeur, mémoire et, dans des environnements réels, réseau et stockage.

Lorsque plusieurs microservices doivent être hébergés sur plusieurs machines, il est nécessaire de décider sur quelle machine placer chaque service. Cette décision influence la répartition de la charge, l'utilisation des ressources et le nombre de machines sollicitées.

Le placement devient plus délicat lorsque les machines n'ont pas toutes les mêmes capacités et que les microservices ont des besoins différents. Le projet propose donc un prototype permettant de comparer plusieurs stratégies de placement dans un environnement contrôlé.

### 1.3. Concept du projet

Le concept consiste à représenter une petite infrastructure hétérogène par trois Workers ayant des capacités CPU et RAM différentes, puis à y placer cinq microservices à l'aide de trois algorithmes.

Chaque algorithme reçoit le même ordre de microservices, les mêmes besoins en ressources et les mêmes capacités de Workers. Il produit une liste d'affectations, l'état des ressources après placement et des indicateurs de performance. Les résultats sont ensuite comparés afin d'identifier les différences entre les stratégies.

Un contrôleur Python central permet de lancer les traitements et d'organiser leur exécution. Docker sert à matérialiser les microservices sous forme de conteneurs pour la démonstration locale.

### 1.4. Problématique

**Comment répartir efficacement des microservices ayant des besoins différents en CPU et en RAM sur un ensemble de Workers hétérogènes, tout en respectant les capacités de chaque Worker et en recherchant une utilisation pertinente des ressources ?**

Cette problématique conduit à plusieurs questions :

- Quel algorithme parvient à placer tous les microservices sans dépasser les capacités disponibles ?
- Quel algorithme utilise le moins de Workers ?
- Quelle stratégie répartit le plus régulièrement la charge entre les Workers ?
- Les algorithmes produisent-ils des résultats différents lorsqu'ils reçoivent exactement les mêmes données ?
- Quel est le coût décisionnel mesuré de chaque algorithme dans le prototype ?

### 1.5. Objectifs

Les objectifs principaux sont les suivants :

1. Concevoir un modèle simple d'infrastructure composée de Workers hétérogènes.
2. Définir un jeu de données commun pour les Workers et les microservices.
3. Implémenter First Fit, Best Fit et Round Robin.
4. Vérifier les contraintes CPU et RAM avant chaque affectation.
5. Gérer les microservices qui ne peuvent pas être placés.
6. Calculer des métriques communes pour faciliter la comparaison.
7. Enregistrer les résultats dans des fichiers JSON.
8. Utiliser Docker pour exécuter une représentation conteneurisée des microservices.
9. Comparer les résultats et identifier les avantages et limites de chaque stratégie.

## 2. Équipe et répartition du travail

Le projet a été réalisé par une équipe de trois étudiants. Le travail a été réparti par algorithme, avec une responsabilité supplémentaire de coordination et d'intégration.

| Membre | Responsabilité principale | Travail réalisé |
|---|---|---|
| Étudiant 1 — Chef de groupe | First Fit et intégration | Préparation de la structure commune, dataset et métriques, développement de First Fit, mise en place du déploiement Docker et du contrôleur principal, intégration et tests globaux |
| Étudiant 2 | Best Fit | Développement indépendant de Best Fit, réutilisation du dataset et des métriques communs, calcul du score CPU/RAM, génération des résultats JSON |
| Étudiant 3 | Round Robin | Développement de Round Robin, parcours circulaire des Workers, vérification des ressources, calcul des métriques et génération des résultats JSON |

La séparation du travail permet à chaque étudiant de développer un algorithme indépendant tout en respectant une interface commune. Le partage du dataset et de la fonction de métriques garantit que les comparaisons sont réalisées sur une base identique.

## 3. Environnement technique et outils utilisés

Le prototype est développé et exécuté dans un environnement local Windows.

| Outil / technologie | Utilisation dans le projet |
|---|---|
| Python | Développement des algorithmes, du contrôleur et du calcul des métriques |
| Docker Engine | Exécution locale des conteneurs représentant les microservices |
| Nginx Alpine | Image utilisée pour les conteneurs de démonstration |
| Git | Gestion des versions du code source |
| GitHub | Hébergement et partage du dépôt de l'équipe |
| Visual Studio Code | Édition et organisation du code |
| PowerShell | Exécution des commandes, tests et vérifications |
| JSON | Enregistrement structuré des résultats et des informations de déploiement |

Le projet utilise notamment les bibliothèques Python standard telles que `dataclasses`, `time`, `json`, `pathlib` et `importlib`. Les algorithmes mesurent leur temps de décision avec `time.perf_counter()`.

**Périmètre technique :** le prototype simule les Workers au niveau logiciel. Il ne constitue pas un déploiement OpenStack et n'utilise pas trois machines indépendantes. Tous les conteneurs Docker sont exécutés par un seul moteur Docker local.

## 4. Architecture et fonctionnement

### 4.1. Architecture logique

L'architecture est organisée autour des éléments suivants :

- **Dataset commun (`common/dataset.py`) :** définit les capacités des Workers et les caractéristiques des microservices.
- **Métriques communes (`common/metrics.py`) :** calcule les indicateurs de placement selon une méthode partagée.
- **Algorithmes :** chaque dossier étudiant contient l'implémentation d'une stratégie.
- **Contrôleur principal :** sert de point d'entrée pour lancer les traitements et les opérations d'intégration.
- **Résultats JSON :** conservent les affectations, les ressources utilisées et restantes ainsi que les métriques.
- **Docker :** permet de lancer les conteneurs de démonstration sur la machine locale.

### 4.2. Déroulement général

1. Le programme charge les définitions des Workers et des microservices.
2. Le contrôleur lance l'algorithme sélectionné.
3. L'algorithme examine les Workers et vérifie les capacités CPU et RAM.
4. Chaque microservice est affecté à un Worker admissible ou déclaré non placé.
5. Les ressources du Worker sélectionné sont mises à jour.
6. Les métriques sont calculées et les résultats sont enregistrés en JSON.
7. Les résultats des algorithmes sont comparés.
8. Pour la démonstration, les microservices affectés peuvent être représentés par des conteneurs Docker locaux.

## 5. Jeu de données

### 5.1. Infrastructure simulée

L'infrastructure contient trois Workers de capacités différentes.

| Worker | CPU total | RAM totale |
|---|---:|---:|
| worker1 | 4 vCPU | 8 Go |
| worker2 | 8 vCPU | 16 Go |
| worker3 | 4 vCPU | 8 Go |
| **Total** | **16 vCPU** | **32 Go** |

Cette configuration est hétérogène, car `worker2` possède deux fois les capacités CPU et RAM de `worker1` et `worker3`.

### 5.2. Microservices

Cinq microservices sont utilisés. Chaque service possède un tenant et des besoins CPU/RAM.

| Microservice | Tenant | CPU demandé | RAM demandée |
|---|---|---:|---:|
| auth | A | 2 vCPU | 2 Go |
| products | B | 3 vCPU | 4 Go |
| payment | A | 2 vCPU | 3 Go |
| notification | C | 1 vCPU | 2 Go |
| reservation | B | 2 vCPU | 3 Go |
| **Total demandé** | — | **10 vCPU** | **14 Go** |

Le même ordre de services et les mêmes besoins sont conservés pour les trois algorithmes.

### 5.3. Contraintes de placement

Un microservice ne peut être affecté à un Worker que si les deux conditions suivantes sont satisfaites :

- CPU disponible du Worker supérieur ou égal au CPU demandé par le service.
- RAM disponible du Worker supérieure ou égale à la RAM demandée par le service.

Après une affectation, les ressources disponibles du Worker sont diminuées des ressources demandées par le microservice. Un service qui ne trouve aucun Worker admissible est déclaré non placé.

## 6. Algorithmes étudiés

### 6.1. First Fit

First Fit parcourt les Workers dans un ordre fixe. Pour chaque microservice, il sélectionne le premier Worker qui possède suffisamment de CPU et de RAM.

**Principe :** placer le service dans le premier Worker admissible, sans rechercher un meilleur score parmi les autres Workers.

**Intérêt :** simplicité et rapidité de décision. Cette stratégie peut concentrer les placements sur les premiers Workers de la liste.

### 6.2. Best Fit

Best Fit examine les Workers admissibles et calcule un score qui tient compte des ressources restantes après l'affectation. Il choisit le Worker ayant le score minimal.

Le score utilisé est :

\[
Score(W)=
\frac{CPU_{\text{restant après placement}}}{CPU_{\text{total}}}
+
\frac{RAM_{\text{restante après placement}}}{RAM_{\text{total}}}
\]

Seuls les Workers satisfaisant les contraintes CPU et RAM sont considérés.

### 6.3. Round Robin

Round Robin parcourt les Workers de manière circulaire. Pour chaque microservice, l'algorithme commence sa recherche à partir de la position courante et sélectionne le premier Worker admissible rencontré. Après une affectation réussie, le point de départ avance circulairement.

**Intérêt :** distribuer les affectations entre les Workers au lieu de toujours privilégier le même ordre fixe.

## 7. Métriques d'évaluation

Les trois algorithmes sont évalués avec les mêmes indicateurs.

| Métrique | Signification |
|---|---|
| Services placés | Nombre de microservices affectés à un Worker |
| Services non placés | Nombre de microservices sans Worker admissible |
| Workers utilisés | Nombre de Workers ayant reçu au moins un service |
| Utilisation CPU | Part du CPU total allouée aux microservices |
| Utilisation RAM | Part de la RAM totale allouée aux microservices |
| Temps de décision | Durée mesurée pour exécuter l'algorithme de placement |

Les taux d'utilisation sont calculés comme suit :

\[
Utilisation\ CPU(\%) = \frac{CPU\ alloué}{CPU\ total}\times100
\]

\[
Utilisation\ RAM(\%) = \frac{RAM\ allouée}{RAM\ totale}\times100
\]

Le temps mesuré correspond au temps de décision de l'algorithme.

## 8. Résultats expérimentaux

### 8.1. Résultats communs

Les trois algorithmes placent les cinq microservices. Aucun service n'est rejeté.

| Indicateur | Résultat |
|---|---:|
| Microservices demandés | 5 |
| Microservices placés | 5 |
| Microservices non placés | 0 |
| CPU alloué | 10 / 16 vCPU |
| RAM allouée | 14 / 32 Go |
| Utilisation CPU globale | 62,50 % |
| Utilisation RAM globale | 43,75 % |

### 8.2. Résultats de First Fit

| Microservice | Tenant | Worker affecté |
|---|---|---|
| auth | A | worker1 |
| products | B | worker2 |
| payment | A | worker1 |
| notification | C | worker2 |
| reservation | B | worker2 |

| Worker | CPU utilisé | RAM utilisée | CPU restant | RAM restante |
|---|---:|---:|---:|---:|
| worker1 | 4 / 4 | 5 / 8 Go | 0 | 3 Go |
| worker2 | 6 / 8 | 9 / 16 Go | 2 | 7 Go |
| worker3 | 0 / 4 | 0 / 8 Go | 4 | 8 Go |

First Fit utilise deux Workers sur trois. Le temps de décision enregistré est de **0,0393 ms**.

### 8.3. Résultats de Best Fit

| Microservice | Tenant | Worker affecté |
|---|---|---|
| auth | A | worker1 |
| products | B | worker3 |
| payment | A | worker1 |
| notification | C | worker3 |
| reservation | B | worker2 |

| Worker | CPU utilisé | RAM utilisée | CPU restant | RAM restante |
|---|---:|---:|---:|---:|
| worker1 | 4 / 4 | 5 / 8 Go | 0 | 3 Go |
| worker2 | 2 / 8 | 3 / 16 Go | 6 | 13 Go |
| worker3 | 4 / 4 | 6 / 8 Go | 0 | 2 Go |

Best Fit utilise les trois Workers. Le temps enregistré est de **0,0941 ms**.

### 8.4. Résultats de Round Robin

| Microservice | Tenant | Worker affecté |
|---|---|---|
| auth | A | worker1 |
| products | B | worker2 |
| payment | A | worker3 |
| notification | C | worker1 |
| reservation | B | worker2 |

| Worker | CPU utilisé | RAM utilisée | CPU restant | RAM restante |
|---|---:|---:|---:|---:|
| worker1 | 3 / 4 | 4 / 8 Go | 1 | 4 Go |
| worker2 | 5 / 8 | 7 / 16 Go | 3 | 9 Go |
| worker3 | 2 / 4 | 3 / 8 Go | 2 | 5 Go |

Round Robin utilise les trois Workers. Le temps enregistré est de **0,0455 ms**.

### 8.5. Tableau comparatif

| Algorithme | Services placés | Non placés | Workers utilisés | CPU | RAM | Temps enregistré |
|---|---:|---:|---:|---:|---:|---:|
| First Fit | 5 | 0 | 2 | 62,50 % | 43,75 % | 0,0393 ms |
| Best Fit | 5 | 0 | 3 | 62,50 % | 43,75 % | 0,0941 ms |
| Round Robin | 5 | 0 | 3 | 62,50 % | 43,75 % | 0,0455 ms |

## 9. Analyse et interprétation

### 9.1. Capacité à placer les services

Les trois algorithmes placent la totalité des cinq microservices. Aucun dépassement des capacités CPU ou RAM n'est observé.

### 9.2. Nombre de Workers utilisés

First Fit utilise deux Workers, alors que Best Fit et Round Robin en utilisent trois. First Fit concentre donc les services sur un nombre plus réduit de Workers.

### 9.3. Équilibre de la répartition

Best Fit utilise les trois Workers, mais `worker1` et `worker3` sont saturés en CPU.

Round Robin répartit les services de façon plus régulière : aucun Worker n'est saturé en CPU ou en RAM. Il présente donc la répartition la plus équilibrée pour ce jeu de données.

### 9.4. Temps de décision

Dans les mesures rapportées, First Fit présente le temps le plus faible, suivi de Round Robin, puis de Best Fit. Ces écarts sont très faibles et peuvent varier d'une exécution à l'autre.

## 10. Déploiement de démonstration avec Docker

Le projet utilise Docker pour représenter les microservices par des conteneurs basés sur l'image `nginx:alpine`.

| Microservice | Port local |
|---|---:|
| auth | 8081 |
| products | 8082 |
| payment | 8083 |
| notification | 8084 |
| reservation | 8085 |

Les conteneurs sont exécutés sur un moteur Docker local unique. Les affectations aux Workers sont donc simulées et associées aux conteneurs par des labels Docker.

## 11. Organisation du dépôt

```text
openstack-microservices-placement/
├── main.py
├── common/
│   ├── dataset.py
│   └── metrics.py
├── infrastructure/
│   ├── controller.py
│   ├── architecture.md
│   └── workers.md
├── student1-first-fit/
├── student2-best-fit/
├── student3-round-robin/
├── comparison/
└── report/
```

## 12. Limites et améliorations possibles

### 12.1. Limites

- Les Workers sont des entités logiques simulées.
- Tous les conteneurs s'exécutent sur un seul moteur Docker local.
- Le jeu de données contient cinq microservices et trois Workers.
- Les temps d'exécution sont sensibles aux conditions de mesure.
- Les critères se limitent essentiellement au CPU et à la RAM.

### 12.2. Améliorations possibles

- Tester davantage de microservices et de Workers.
- Ajouter le réseau, le stockage et les dépendances entre services.
- Répéter les mesures et calculer les moyennes.
- Étudier des stratégies dynamiques basées sur la charge.
- Déployer sur plusieurs hôtes réels ou avec un outil d'orchestration.

## 13. Conclusion générale

Ce projet a permis de concevoir un prototype de simulation et de comparaison de trois algorithmes de placement : First Fit, Best Fit et Round Robin.

Les trois stratégies ont placé tous les services sans rejet et ont atteint une utilisation globale identique : 62,50 % du CPU et 43,75 % de la RAM. Cependant, leurs répartitions diffèrent. First Fit utilise seulement deux Workers, Best Fit utilise les trois Workers et Round Robin fournit la répartition la plus équilibrée pour ce jeu de données.

Le choix dépend donc de l'objectif recherché : concentration des charges avec First Fit ou meilleure répartition avec Round Robin.

---

## Annexe — Résumé des résultats

- **Infrastructure :** 3 Workers, 16 vCPU et 32 Go RAM.
- **Charge :** 5 microservices, 10 vCPU et 14 Go RAM demandés.
- **First Fit :** 5 placés, 2 Workers utilisés, 0,0393 ms.
- **Best Fit :** 5 placés, 3 Workers utilisés, 0,0941 ms.
- **Round Robin :** 5 placés, 3 Workers utilisés, 0,0455 ms.
- **Meilleure concentration :** First Fit.
- **Répartition la plus équilibrée :** Round Robin.
