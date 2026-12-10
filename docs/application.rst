Application web Streamlit
==========================

Architecture
------------

Interface : GUI/app.py. Calculs indépendants de Streamlit :
Python/cristallisation.py. Tests : Python/test_cristallisation.py.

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

Équations et hypothèses
-----------------------

Les défauts de l'application sont F = 1000 kg/h, H3BO3 = 15 % massique,
Na2SO4 = 1 %, eau = 84 %, Talim = 80 °C, V = 400 kg/h, Teb = 102,7 °C,
Tf = 20 °C et rétention de liqueur = 0,055 kg/kg de cristaux secs.

La solubilité S est exprimée en g H3BO3/100 g eau et interpolée
linéairement. Pour WL, eau restante en kg/h, le débit de cristaux secs vaut :

.. math::

   C = \max\left(0, m_{H_3BO_3,alim} -
   \frac{S(T_f)}{100} W_L\right)

La liqueur retenue a la composition des eaux mères. Le rendement inclut
l'acide contenu dans cette liqueur; la pureté sèche est H3BO3/(H3BO3 +
Na2SO4). On suppose tout le sulfate soluble et les cristaux anhydres de
H3BO3. Les capacités calorifiques sont des moyennes massiques eau/solutés.
Les surfaces sont estimées avec A = Q/(U DTLM), vapeur condensante et
refroidisseur à contre-courant.

Écart à vérifier
----------------

Le cas par défaut donne environ 135,6 kg/h de produit humide, 85,9 % de
récupération d'acide, 99,88 % de pureté sèche et 60,7 kW au refroidisseur.
Le bilan thermique pondéré avec la formule demandée donne environ 274,3 kW
pour l'évaporateur. La valeur dépend du Cp massique moyen calculé à partir
de la composition de l'alimentation.

Limites
-------

Le modèle ne calcule pas coefficients d'activité, hydrates, précipitation
de sulfate, cinétique ou granulométrie. Le séchage est supposé ne pas
déshydrater le H3BO3 anhydre modélisé; cette hypothèse est à vérifier
expérimentalement avant toute conclusion de pureté. Les résultats sont
pédagogiques et non un dimensionnement industriel.
