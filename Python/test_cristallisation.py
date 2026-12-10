"""Tests pytest des calculs."""
import pytest
from cristallisation import Parametres, calculer, solubilite_g_100g_eau, rendement_pour_temperature

def test_solubilite_et_interpolation():
    assert solubilite_g_100g_eau(20)==pytest.approx(4.87)
    assert solubilite_g_100g_eau(15)==pytest.approx(4.26)

def test_solubilite_hors_tableau():
    with pytest.raises(ValueError,match="hors du tableau"): solubilite_g_100g_eau(104)

def test_cas_de_base():
    r=calculer()
    assert r["cristaux_humides_kg_h"]==pytest.approx(135.64,abs=.02)
    assert r["rendement_pct"]==pytest.approx(85.9,abs=.1)
    assert r["purete_seche_pct"]==pytest.approx(99.88,abs=.02)

def test_fermeture_masse():
    r=calculer()
    assert 400+r["cristaux_humides_kg_h"]+r["eaux_meres_sortie_kg_h"]==pytest.approx(1000)
    assert r["sulfate_produit_kg_h"]+r["courants"][-1]["Na2SO4 (kg/h)"]==pytest.approx(10)

def test_fraction_incoherente():
    with pytest.raises(ValueError,match="Fractions massiques"): calculer(Parametres(fraction_h3bo3=.8,fraction_na2so4=.3))

def test_cristallisation_dans_evaporateur_refusee():
    with pytest.raises(ValueError,match="cristalliser dans l'évaporateur"): calculer(Parametres(eau_evaporee_kg_h=500))

def test_temperature_finale_hors_domaine():
    with pytest.raises(ValueError,match="hors du tableau"): calculer(Parametres(temperature_finale_C=110))

def test_refroidissement_plus_pousse_augmente_recuperation():
    assert rendement_pour_temperature(12)>rendement_pour_temperature(30)

def test_chaleurs_et_surfaces():
    r=calculer()
    # La formule saisie donne environ 274 kW à l'évaporateur.
    assert r["q_evaporateur_kW"]==pytest.approx(274.3,abs=.5)
    assert r["q_refroidisseur_kW"]==pytest.approx(60.1,abs=.2)
    assert r["surface_evaporateur_m2"]>0 and r["surface_refroidisseur_m2"]>0
