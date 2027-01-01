<h4 align="center">

[English](README.md) | [Français](README.fr.md)

</h4>

---

<div align="center">

# Robot auto-équilibré par apprentissage par renforcement

**De CartPole à la commande d’un robot à deux roues sur Arduino Uno**

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![Jupyter](https://img.shields.io/badge/Jupyter-Notebook-F37626?logo=jupyter&logoColor=white)
![Stable-Baselines3](https://img.shields.io/badge/Stable--Baselines3-PPO-6042a6)
![Arduino](https://img.shields.io/badge/Arduino-Uno-00979D?logo=arduino&logoColor=white)
[![MIT](https://img.shields.io/badge/License-MIT-2ea44f)](LICENSE)

</div>

---

<div align="center">
  <img width="2560" height="1440" alt="elf-Balancing Robot With PPO" src="https://github.com/user-attachments/assets/3dd6ca5a-b3d9-40b9-9304-e7c8483d9fce" />
</div>

---

## Sommaire

- **[Présentation](#présentation)**
- **[Résultats sur CartPole](#résultats-sur-cartpole)**
- **[Objectifs](#objectifs)**
- **[Contrôleur du robot](#contrôleur-du-robot)**
- **[Méthodologie](#méthodologie)**
- **[Structure du projet](#structure-du-projet)**
- **[Prise en main](#prise-en-main)**
- **[Limites](#limites)**
- **[Documentation](#documentation)**
- **[Auteur](#auteur)**
- **[Licence](#licence)**

---

## Présentation

Quand un robot à deux roues penche vers l’avant, les roues doivent avancer pour se replacer sous son centre de masse. Jusqu’où avancer et quand ralentir ? Ce projet étudie si un petit réseau de neurones entraîné en simulation peut prendre ces décisions sur un **Arduino Uno**.

**État du projet** · Vous pouvez déjà [entraîner et évaluer PPO sur CartPole](#prise-en-main). Le modèle mathématique, la conception du contrôleur et le squelette du programme Arduino sont disponibles. Le simulateur du robot, les outils d’entraînement et l’export du réseau restent à développer.

## Résultats sur CartPole

Le [notebook 01](notebooks/01_cartpole_ppo.ipynb) compare une politique entraînée par Proximal Policy Optimization (PPO) à des actions aléatoires sur `CartPole-v1`. Les deux politiques partent des mêmes 20 conditions initiales. Chaque pas de temps rapporte un point, dans la limite de 500 par épisode.

<div align="center">

| Politique | Nombre moyen de pas | Écart-type | Épisodes de 500 pas |
|---|---:|---:|---:|
| Aléatoire | 25,15 | 13,05 | 0/20 |
| **PPO** | **500** | **0** | **20/20** |

</div>

Résultats d’un entraînement sur CPU avec la graine 42 et 50 176 pas pour un budget de 50 000. L’évaluation utilise les graines 1000 à 1019 et les actions déterministes de PPO.

Sur CartPole, l’agent choisit entre gauche et droite. Sur le robot, il devra aussi doser chaque correction. La durée de maintien en équilibre du robot reste à mesurer.

## Objectifs

- Vérifier la dynamique d’un pendule inversé sur deux roues.
- Comparer PPO à un régulateur PID ou LQR à conditions initiales identiques.
- Mesurer si l’Uno peut lire les capteurs, exécuter le réseau et commander les moteurs en **10 ms**.

## Contrôleur du robot

Le contrôleur envisagé utilise quatre mesures. Les codeurs mesurent la rotation des roues par rapport au châssis. Le simulateur devra donc reproduire les valeurs que fourniraient ces codeurs.

| Source | Entrées dans l’ordre du réseau | Unités |
|---|---|---|
| Centrale inertielle (IMU) | Angle de tangage, vitesse angulaire autour de l’axe Y du châssis | rad, rad/s |
| Codeurs des roues | Déplacement relatif moyen, vitesse relative moyenne des roues | m, m/s |

<div align="center">
  <img src="docs/images/policy_network.svg" width="900" alt="Quatre entrées normalisées, deux couches de huit neurones et une commande moteur bornée" />
</div>

Le réseau proposé pour l’acteur compte **121 paramètres**. Sa sortie, comprise entre `−1` et `+1`, commande les deux roues ensemble. Le signe fixe le sens de rotation et la valeur absolue détermine le rapport cyclique du signal PWM. Cette première version ne prévoit pas de virage.

## Méthodologie

**Première expérience** · À partir des [équations du mouvement plan](docs/mathematical_model.md), définir les sens positifs du tangage, de la rotation des roues et du couple. Lâcher le robot simulé sans commande moteur depuis deux inclinaisons opposées de même amplitude. Tracer le tangage et le déplacement de l’essieu en fonction du temps. Si les conditions sont symétriques, les courbes doivent être symétriques par rapport à l’axe du temps. Appliquer ensuite une brève impulsion aux moteurs et vérifier le sens du mouvement.

| Étape suivante | Données à recueillir |
|---|---|
| Régulation | Courbes de retour à l’équilibre avec un PID ou un LQR |
| Entraînement de PPO | Courbes d’apprentissage et essais reproductibles |
| Comparaison des contrôleurs | Durée en équilibre, erreur de tangage et dérive des roues à perturbations identiques |
| Inférence embarquée | Écarts entre les prédictions Python et C++, mémoire flash, SRAM et durée maximale observée d’un cycle |
| Essais physiques | Étalonnage des capteurs, réponse des moteurs et comparaison des trajectoires réelles et simulées |

## Structure du projet

```text
Self-Balancing-Robot/
├── docs/               Modèles et schémas
├── notebooks/          CartPole et plan d’entraînement du robot
├── simulation/         Dynamique et environnement Gymnasium (prévu)
├── policy/             Conventions communes (prévu)
├── training/           Entraînement et évaluation (prévu)
├── deployment/         Export vers C++ (prévu)
├── firmware/           Configuration PlatformIO et squelette Arduino
├── hardware/           CAO et schémas électriques (prévu)
├── tests/              Tests automatisés (prévu)
├── experiments/        Mesures simulées et physiques (prévu)
├── requirements.txt    Dépendances Python
├── README.md           Anglais
└── README.fr.md        Français
```

## Prise en main

Pour l’exercice CartPole, installez Git et Python avec pip. Un processeur suffit et aucun matériel robotique n’est nécessaire.

```bash
git clone https://github.com/t4lhawi/Self-Balancing-Robot.git
cd Self-Balancing-Robot
python -m venv .venv
```

**Windows (PowerShell)**

```powershell
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux**

```bash
source .venv/bin/activate
```

Installez les dépendances de CartPole et ouvrez le notebook.

```bash
python -m pip install numpy matplotlib jupyter gymnasium torch stable-baselines3
python -m jupyter lab notebooks/01_cartpole_ppo.ipynb
```

Choisissez **Run → Run All Cells**. Le notebook trace les récompenses pendant l’entraînement, affiche les valeurs du tableau d’évaluation et trace l’angle du pendule sur un autre épisode. Pour tester un autre taux d’apprentissage, modifiez `learning_rate` et relancez les cellules en conservant les mêmes graines aléatoires.

Le fichier [requirements.txt](requirements.txt) inclut aussi PyBullet et PyYAML pour les futures simulations du robot.

## Limites

- Le [notebook 02](notebooks/02_robot_training.ipynb) décrit l’entraînement du robot et dépend de modules encore à développer.
- Les fonctions `setup()` et `loop()` du [programme Arduino](firmware/src/main.cpp) sont vides. La compilation nécessite le fichier `firmware/include/model_weights.h` que devra produire l’outil d’export. La commande des moteurs et la gestion des défauts restent à implémenter.

## Documentation

| Note technique en anglais | Contenu |
|---|---|
| [Modèle mathématique](docs/mathematical_model.md) | Coordonnées, équations et vérifications de la première expérience |
| [Architecture du système](docs/architecture.md) | Simulation, déploiement et vérifications avant les essais physiques |
| [Interface de la politique](docs/policy_interface.md) | Normalisation des entrées, commande moteur et budget mémoire de l’Uno |

## Auteur

**Mohamed Talhaoui** · [@t4lhawi](https://github.com/t4lhawi)

## Licence

[Licence MIT](LICENSE)
