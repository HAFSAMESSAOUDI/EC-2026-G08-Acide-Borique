Application web Streamlit
==========================

Architecture
------------

Interface : GUI/app.py. Calculs : Python/cristallisation.py. Tests :
Python/test_cristallisation.py.

Installation et lancement sous Windows
---------------------------------------

Depuis la racine du dépôt, avec Python 3.10 ou supérieur :

.. code-block:: powershell

   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   python -m pip install -r GUI/requirements.txt
   python -m streamlit run GUI/app.py

Tests :

.. code-block:: powershell

   python -m pytest Python/test_cristallisation.py -v

Ébullition calculée selon la pression
-------------------------------------

La pression absolue du flux d'entrée (kPa) est une entrée modifiable. La
température d'ébullition est le résultat calculé pour le concentré après
évaporation. On suppose qu'il n'y a pas de perte de charge jusqu'à
l'évaporateur.

La pression de vapeur de l'eau est calculée avec la relation auxiliaire
IAPWS-95. Le point de bulle suit la loi de Raoult idéale :

.. math::

   P = x_{eau} P^{sat}_{eau}(T_b), \qquad
   x_{eau} = \frac{n_{eau}}{n_{eau}+n_{H_3BO_3}+n_{Na_2SO_4}}

H3BO3 et Na2SO4 sont supposés non volatils et non dissociés. Cette
hypothèse idéale diffère du paquet ELECNRTL et de la chimie globale configurés
dans le cas Aspen Plus; elle ne représente ni l'ionisation ni les coefficients
d'activité. Aspen spécifie le flash d'évaporation à 80 °C; le point de bulle
calculé par Python n'est donc pas une température de sortie directement
comparée au bloc Aspen.

Rétention de liqueur calculée
-----------------------------

La rétention n'est plus une entrée. Elle est estimée par le volume de
liqueur qui remplit les vides d'un gâteau filtré supposé saturé :

.. math::

   V_s = \frac{C}{\rho_s}, \qquad
   V_{vides} = V_s \frac{\varepsilon}{1-\varepsilon}, \qquad
   m_{liq,ret} = \rho_{liq} V_{vides}

La porosité epsilon est modifiable; la valeur par défaut 0,40 est une
hypothèse de tassement aléatoire de particules approximativement sphériques,
pas une mesure de ces cristaux. La densité cristalline par défaut est
1435 kg/m³. La densité de la liqueur est approchée par celle de l'eau
saturée à Tf; l'effet des solutés sur la densité est donc négligé.

Ce modèle de gâteau saturé donne environ 59,6 kg/h de liqueur retenue pour
le cas par défaut. Le fichier Aspen spécifie son propre filtre (dont
``FLUID-LOAD = 0.055``); les deux modèles ne sont pas comparables sans les
résultats calculés du filtre Aspen et une définition confirmée des bases de
ces paramètres. L'application ne simule pas encore le lavage ni le flash aval
à 110 °C du cas Aspen.

Autres calculs et limites
-------------------------

La table utilisée pour les cristaux est le profil du bloc Aspen
``CRSTLZER`` (0 à 100 °C, ``SOL-BASIS=SOLVENT``, ``SOL-TYPE=RATIO``), converti
en g H3BO3/100 g d'eau puis interpolé linéairement. Pour WL, eau restante en
kg/h :

.. math::

   C = \max\left(0, m_{H_3BO_3,alim} -
   \frac{S(T_f)}{100} W_L\right)

Le rendement inclut l'acide dissous dans la liqueur retenue. La pureté
sèche est H3BO3/(H3BO3 + Na2SO4), avec sulfate supposé non cristallisé.
Les puissances utilisent les capacités calorifiques massiques pondérées;
les surfaces utilisent A = Q/(U DTLM), vapeur condensante et refroidissement
à contre-courant.

Le modèle Python ne reproduit pas l'équilibre ELECNRTL, la séparation à
80 °C, le lavage Aspen, ni le flash aval à 110 °C. Il n'inclut pas non plus
les hydrates, la cinétique ni la distribution de taille. Le gâteau saturé et la densité de
liqueur assimilée à celle de l'eau sont des approximations de premier
calcul, pas un dimensionnement industriel.

Sources des équations et propriétés
-----------------------------------

IAPWS-95, formulation thermodynamique et relations auxiliaires de pression
de saturation et densité de l'eau, document NIST :
https://tsapps.nist.gov/publication/get_pdf.cfm?pub_id=935265

Coulson & Richardson, Chemical Engineering, chapitre Filtration : bilan de
volume du gâteau et masse de liquide retenue dans ses vides :
https://madar-ju.com/storage/images/files/file_1738780777L0d6B.pdf

PubChem, propriétés de l'acide borique cristallin :
https://pubchem.ncbi.nlm.nih.gov/compound/boric%20acid

AIChE Journal, porosité des lits aléatoires de particules sphériques :
https://aiche.onlinelibrary.wiley.com/doi/10.1002/aic.14284
