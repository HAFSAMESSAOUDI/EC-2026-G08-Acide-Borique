Simulation du procédé avec Aspen Plus
=====================================

Fichier du cas
--------------

Le dépôt contient ``Aspen/Acide_Borique_G08.bkp``, une sauvegarde du cas
Aspen Plus V14 utilisant ELECNRTL et une chimie globale. Consulter
``Aspen/README.md`` pour les paramètres relevés dans le fichier. Le BKP
contient des spécifications d'entrée; ce n'est pas un rapport de calcul.

Configuration lue dans le cas
-----------------------------

L'alimentation ``ALIM`` est définie à 1000 kg/h, 80 °C et 1 atm, avec 84 %
massique d'eau, 15 % de H3BO3 dissous (``HYDRO-02``) et 1 % de Na2SO4.
La spécification ``DEBITEV`` vise 400 kg/h d'eau dans le courant ``VAPEUR``.
Le bloc ``SEPAR01`` est réglé à 80 °C et 1 atm.

Le cristalliseur ``CRSTLZER`` fonctionne à 20 °C et 1 atm. La réaction de
cristallisation transfère le soluté ``HYDRO-02`` du sous-courant ``MIXED``
vers le produit solide ``HYDRO-01`` dans ``CISOLID``. Le profil de solubilité
est spécifié de 0 à 100 °C sur une base solvant.

Un échangeur ``B4`` de type ``CLCHNG`` est placé entre le flash évaporateur et
le cristalliseur; vérifier sa condition de sortie dans l'interface Aspen, car
le fichier de sauvegarde ne fournit pas de consigne lisible pour ce bloc.

Après l'évaporation nominale, le bilan global donnerait 150 kg/h de H3BO3
pour 440 kg/h d'eau, soit 34,1 g H3BO3/100 g d'eau. Le profil du cas donne
23,7 g/100 g à 80 °C. Si la liqueur reste à 80 °C, elle pourrait donc être
sursaturée avant le cristalliseur. Il faut vérifier la température et les
phases en sortie de ``B4`` et de ``SEPAR01`` dans les résultats Aspen; le BKP
seul ne permet pas de confirmer où la cristallisation commence.

Le cas comprend ensuite un filtre ``FILTRE``, un lavage ``LAVEUR`` avec un
courant d'eau de lavage défini à 1 kg/h et 10 °C, puis un bloc ``FLASH2``
à 110 °C et 1 atm. La température seule ne prouve pas que le produit final
est sec : contrôler les débits d'eau résiduelle, le solide récupéré et la
convergence du bloc dans les résultats Aspen. Le modèle ne décrit pas une
réaction de déshydratation de H3BO3 en l'absence d'une réaction explicitement
configurée.

Le chauffage à l'air de H3BO3 au-dessus de 100 °C peut graduellement former
HBO2, selon le temps de chauffage. La fiche technique `US Borax publiée par
l'USDA <https://www.ams.usda.gov/sites/default/files/media/Boric%20Acid%20TR.pdf#page=21>`_
signale cette déshydratation. Le flash à 110 °C ne suffit donc pas à confirmer
un produit sec sous forme H3BO3; vérifier l'eau résiduelle et la forme chimique.

Reproduction et validation
--------------------------

#. Ouvrir ``Aspen/Acide_Borique_G08.bkp`` dans Aspen Plus V14.
#. Lancer le calcul et vérifier l'état de chaque bloc, en particulier
   ``CRSTLZER``, ``FILTRE``, ``LAVEUR`` et ``FLASH2``.
#. Exporter les débits de courants et les bilans matière/énergie après une
   exécution convergée.
#. Reporter les résultats avec leurs unités dans
   ``Resultats/comparaison.csv`` avant toute comparaison avec Python.

L'application Python n'est pas reliée au moteur Aspen. Elle utilise des
équations simplifiées; le paquet ELECNRTL, la chimie globale, le filtre, le
lavage et le flash à 110 °C ne sont pas tous reproduits à l'identique. Les
écarts doivent être discutés à partir de résultats Aspen effectivement
calculés, et non à partir des seules spécifications du fichier BKP.
