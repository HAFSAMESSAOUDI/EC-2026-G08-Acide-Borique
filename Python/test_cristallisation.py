"""Tests pytest du point de bulle, du gâteau filtré et des bilans."""
from dataclasses import replace
import pytest
from cristallisation import (
    Parametres, calculer, solubilite_g_100g_eau,
    rendement_pour_temperature,
)

def test_solubilite_et_interpolation():
    assert solubilite_g_100g_eau(20) == pytest.approx(4.94)
    assert solubilite_g_100g_eau(15) == pytest.approx(4.29)

def test_solubilite_hors_tableau():
    with pytest.raises(ValueError, match="hors du tableau"):
        solubilite_g_100g_eau(101)

def test_point_bulle_par_raoult_au_cas_defaut():
    assert calculer()["temperature_ebullition_C"] == pytest.approx(102.724, abs=0.01)

def test_augmenter_pression_augmente_point_bulle():
    p = Parametres()
    tb0 = calculer(p)["temperature_ebullition_C"]
    tb1 = calculer(replace(p, pression_entree_kPa_abs=103.0))["temperature_ebullition_C"]
    assert tb1 > tb0

def test_baisser_pression_baisse_point_bulle():
    p = Parametres()
    tb0 = calculer(p)["temperature_ebullition_C"]
    tb1 = calculer(replace(p, pression_entree_kPa_abs=80.0))["temperature_ebullition_C"]
    assert tb1 < tb0

def test_retention_calcul_par_volume_des_pores():
    r = calculer()
    C = r["cristaux_secs_kg_h"]
    eps = r["porosite_gateau"]
    rho_l = r["densite_liqueur_approchee_kg_m3"]
    rho_s = r["parametres"].densite_cristaux_kg_m3
    attendu = C/rho_s * eps/(1-eps) * rho_l
    assert r["liqueur_retenue_kg_h"] == pytest.approx(attendu)
    assert r["retention_kg_par_kg_cristal"] == pytest.approx(attendu/C)

def test_cas_de_base_et_fermeture_matiere():
    r = calculer()
    assert r["cristaux_secs_kg_h"] == pytest.approx(128.264, abs=0.01)
    assert r["cristaux_humides_kg_h"] > r["cristaux_secs_kg_h"]
    assert 400+r["cristaux_humides_kg_h"]+r["eaux_meres_sortie_kg_h"] == pytest.approx(1000)
    assert r["sulfate_produit_kg_h"]+r["courants"][-1]["Na2SO4 (kg/h)"] == pytest.approx(10)

def test_fraction_incoherente():
    with pytest.raises(ValueError, match="Fractions massiques"):
        calculer(Parametres(fraction_h3bo3=0.8, fraction_na2so4=0.3))

def test_cas_aspen_cible_evaporation_400_kg_h():
    r = calculer(Parametres(eau_evaporee_kg_h=400.0))
    assert r["eau_liquide_kg_h"] == pytest.approx(440.0)
    assert r["temperature_ebullition_C"] == pytest.approx(102.724, abs=0.01)

def test_temperature_finale_hors_domaine():
    with pytest.raises(ValueError, match="hors du tableau"):
        calculer(Parametres(temperature_finale_C=110))

def test_pression_invalide():
    with pytest.raises(ValueError, match="positive et absolue"):
        calculer(Parametres(pression_entree_kPa_abs=0))

def test_porosite_invalide():
    with pytest.raises(ValueError, match="porosité"):
        calculer(Parametres(porosite_gateau=1.0))

def test_refroidissement_plus_pousse_augmente_recuperation():
    assert rendement_pour_temperature(12) > rendement_pour_temperature(30)

def test_puissances_et_surfaces_positives():
    r = calculer()
    assert r["q_evaporateur_kW"] > 0 and r["q_refroidisseur_kW"] > 0
    assert r["surface_evaporateur_m2"] > 0 and r["surface_refroidisseur_m2"] > 0
