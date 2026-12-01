# Réseau de capteurs sur bus CAN – nœuds STM32 et IHM de supervision PyQt5

*[English version](README.md)*

Un petit réseau de type industriel : plusieurs cartes **STM32 NUCLEO-F103RB**, chacune avec ses capteurs, partagent un **bus CAN à 500 kbit/s**. Un PC Linux lit toutes les trames avec **SocketCAN** et affiche les valeurs en direct dans une fenêtre **PyQt5**, avec un cube **OpenGL** qui suit l'orientation mesurée par la centrale inertielle. L'IHM renvoie aussi des commandes sur le bus. Projet d'équipe du module communication réseau et système (CRS) de l'ENIB, de février à avril 2024.

![Réseau CAN](docs/img/can_network.png)

## Le réseau

Chaque nœud exécute le même firmware de base (pilotes HAL, pilote CAN avec un filtre d'acceptation sur quatre identifiants au plus), avec un bloc capteur activé à la compilation dans `main.c`.

| Nœud | Capteurs / actionneurs | Trames émises | Trames reçues |
|---|---|---|---|
| Centrale inertielle | MPU9250 : accéléromètre, gyroscope, magnétomètre | `10`, `11`, `12` : roulis φ, tangage θ, lacet ψ (× 10) | – |
| Lumière / distance | VL6180X : temps de vol et luminosité ambiante | `19` : éclairement (lux), `20` : distance (mm) | `4` : bascule lumière / distance |
| Environnement | capteurs de pression, d'humidité et de température (code absent de ce dépôt) | `21`, `22`, `23` (× 1000) | – |
| **Vent** | anémomètre à coupelles, moteur Dynamixel XL430 | `0x18` (24) : vitesse du vent (km/h), `0x19` (25) : moteur démarré / arrêté | `1` : marche/arrêt moteur, `2` : vitesse moteur, `3` : seuil de démarrage |

Toutes les trames utilisent des identifiants standard sur 11 bits et une donnée d'un octet, ou un entier big-endian pour les valeurs mises à l'échelle.

## Le nœud vent (firmware de ce dépôt)

`firmware/rescapt/src/main.c` avec `DYN_ANEMO` activé :

1. **Vitesse du vent.** Les impulsions de l'anémomètre servent directement d'horloge à **TIM1** (horloge externe sur TI1, avec un filtre d'entrée contre les rebonds). Toutes les 500 ms, le firmware remet le compteur à zéro, attend, le lit et convertit le nombre d'impulsions en km/h.
2. **Envoi CAN.** La vitesse part dans la trame `0x18` à chaque cycle.
3. **Commande du moteur.** Quand le vent dépasse le seuil de démarrage, ou quand l'IHM l'impose, le servomoteur **Dynamixel** tourne en mode vitesse à la consigne choisie dans l'IHM et sa LED s'allume. Sous le seuil, il s'arrête. La trame `0x19` signale chaque démarrage et chaque arrêt une seule fois, sur le front.
4. **Commandes.** L'interruption de réception CAN (`can_callback`) met à jour l'état du moteur, sa vitesse et le seuil de démarrage à partir des trames `1`, `2` et `3`.

Le Dynamixel est piloté par une UART avec le protocole Dynamixel 2.0 (paquets avec un CRC-16) (`dynamixel.c`) : couple, mode de fonctionnement, consigne de vitesse, LED.

## L'IHM de supervision

`gui/can_gui.py` ouvre `can0` avec **python-can** et l'interroge depuis un timer Qt :
- un afficheur LCD par valeur, les trois angles de la centrale étant lissés sur les trois dernières trames ;
- un cube 3D (`gui/cubegl.py`, PyOpenGL dans un `QGLWidget`) tourné selon les angles mesurés ;
- des boutons et des champs qui envoient les trames `1` à `4` : démarrer le moteur, régler sa vitesse (0–255), régler le seuil de vent (0–60 km/h), basculer le capteur lumière / distance.

```bash
sudo ip link set can0 up type can bitrate 500000
pip install pyqt5 pyopengl numpy python-can
python gui/can_gui.py
```

## Organisation du dépôt

```
firmware/rescapt/     projet STM32CubeIDE pour la NUCLEO-F103RB
  src/main.c          choix du nœud, logique du nœud vent, callback CAN
  src/drv_can.c       initialisation CAN, timings, filtres d'acceptation, IRQ
  src/anemo.c         TIM1 configuré en compteur d'impulsions
  src/dynamixel.c     protocole Dynamixel 2.0 sur UART
  src/mpu9250.c, src/vl6180x/   pilotes utilisés par les autres nœuds
gui/
  can_gui.py          fenêtre de supervision PyQt5
  cubegl.py           widget du cube OpenGL
docs/make_figure.py   trace la figure du réseau
```

## Compilation

Importer `firmware/rescapt` dans STM32CubeIDE (*File > Import > Existing Projects into Workspace*), compiler et flasher une NUCLEO-F103RB équipée d'un transceiver CAN. Le nœud se choisit dans le bloc de `#define` en tête de `main.c`.

## Crédits

Module CRS de l'ENIB, 2024. Équipe : Maël Madec, Youenn Lagadic, Malo Follain et Théo de Morais. Le firmware de base (HAL, pilotes CAN, I2C, SPI et UART, bibliothèques des capteurs) a été fourni par l'équipe enseignante de l'ENIB. Le dépôt contient le firmware du nœud vent et l'IHM ; les autres nœuds utilisaient la même base avec leur propre bloc capteur, et leur code final n'est pas inclus. Les bibliothèques HAL et CMSIS de STMicroelectronics gardent leurs licences.
