# Simulation DWSIM

## Fichiers

- G08_Acide_Borique.dwxml : fichier natif de la simulation.
- acide_borique_G08.json : définition du composé utilisateur « Boric acid G08 » (H3BO3), à importer dans DWSIM si le composé n’est pas déjà disponible.

Le XML enregistre le build DWSIM 9.0.5.0. La capture du flowsheet indique le paquet thermodynamique Raoul's Law (2).

## Limites de la représentation

Le composé H3BO3 est défini dans le JSON utilisateur avec plusieurs propriétés constantes approximatives, explicitement signalées comme hypothèses dans les commentaires du fichier. Elles doivent être justifiées ou remplacées par des données documentées avant de tirer des conclusions quantitatives.

Le bloc CS-1 est un séparateur de composants dont les débits de sortie sont spécifiés. Il sert à fermer une séparation matière imposée; il ne calcule pas l’équilibre de cristallisation solide-liquide. Sur le flowsheet observé, les sorties sont des courants matière liquides. Le courant nommé « Cristaux humides » ne constitue donc pas à lui seul une phase solide calculée.

Avant validation, documenter les conditions des courants, la pression, les charges thermiques, la source des propriétés du composé et les bilans de matière. Comparer les sorties à Python avec des entrées identiques.
