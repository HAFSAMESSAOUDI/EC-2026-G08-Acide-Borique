Résultats et comparaison Aspen Plus/Python
==========================================

Comparer les modèles sur des scénarios identiques. Définir les indicateurs :
rendement, pureté, consommation énergétique, récupération d'eau, productivité
ou granulométrie selon le sujet.

Le fichier Aspen fourni est une sauvegarde du cas, sans rapport de résultats calculés. Le CSV ci-dessous contient uniquement les en-têtes; compléter les valeurs après une exécution convergée, sans inventer de résultats :

.. literalinclude:: ../Resultats/comparaison.csv
   :language: text

Après ajout des résultats, remplacer cet extrait par un tableau avec cette syntaxe :

.. code-block:: rst

   .. csv-table:: Comparaison des scénarios
      :file: ../Resultats/comparaison.csv
      :header-rows: 1

Ajouter les graphiques, les valeurs numériques avec unités et les scripts associés.
Quantifier les écarts et discuter leurs causes : hypothèses, propriétés, solveurs,
convergence et données d'entrée. Ne pas utiliser le seul accord entre deux modèles
comme preuve de validation physique.
