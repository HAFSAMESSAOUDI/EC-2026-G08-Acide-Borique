# Simulation Aspen Plus

Fichier de sauvegarde fourni : `Acide_Borique_G08.bkp` (Aspen Plus V14, option-set `ELECNRTL`). Ouvrir ce fichier dans Aspen Plus et lancer le calcul pour obtenir les résultats; le fichier est une sauvegarde de cas, pas un rapport de résultats validés.

## Réglages lus dans le cas

- Alimentation `ALIM` : 1000 kg/h, 80 °C, 1 atm; fractions massiques d'entrée : eau 0,84, H3BO3 dissous (`HYDRO-02`) 0,15, Na2SO4 0,01.
- Évaporation : spécification `DEBITEV` visant 400 kg/h d'eau dans `VAPEUR`; flash `SEPAR01` configuré à 80 °C et 1 atm.
- Cristalliseur `CRSTLZER` : 20 °C et 1 atm; transfert de `HYDRO-02` (MIXED) vers `HYDRO-01` (CISOLID); profil de solubilité 0–100 °C.
- Filtre `FILTRE`, lavage `LAVEUR` et flash aval `FLASH2` sont présents. Le flash aval est spécifié à 110 °C et 1 atm. Vérifier dans Aspen le statut de convergence et le débit d'eau résiduelle du produit avant de le qualifier de sec.

## Vigilance sur le séchage

Au-dessus de 100 °C, H3BO3 chauffé à l'air peut graduellement perdre de l'eau et former HBO2; à 110 °C, l'étendue dépend du temps de chauffage. Le fichier ne définit pas de réaction de déshydratation. Voir la [fiche technique US Borax](https://www.ams.usda.gov/sites/default/files/media/Boric%20Acid%20TR.pdf#page=21).

Le modèle Python n'est pas connecté au moteur Aspen. Ses calculs restent des bilans simplifiés; ses hypothèses de rétention de liqueur et ses calculs thermodynamiques ne doivent pas être présentés comme les résultats Aspen. Ajouter le rapport Aspen ou ses débits de courants après une exécution convergée pour établir une comparaison vérifiable.
