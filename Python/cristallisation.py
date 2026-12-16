"""Bilans simplifiés avec point de bulle et rétention de gâteau calculés."""
from dataclasses import dataclass, replace
from math import exp, isclose, log

# Profil de solubilité lu dans Aspen/Acide_Borique_G08.bkp, SOL-BASIS=SOLVENT
# et SOL-TYPE=RATIO; conversion g H3BO3/g eau vers g/100 g eau.
SOLUBILITE_G_100G_EAU = (
    (0, 2.59), (10, 3.64), (20, 4.94), (25, 5.74), (30, 6.78),
    (40, 8.73), (50, 11.41), (60, 14.90), (70, 18.97),
    (80, 23.70), (90, 30.26), (100, 37.90),
)
MM_EAU_G_MOL = 18.01528
MM_NA2SO4_G_MOL = 142.04
TC_EAU_K = 647.096
PC_EAU_KPA = 22064.0
A_IAPWS = (-7.85951783, 1.84408259, -11.7866497, 22.6807411, -15.9618719, 1.80122502)
RHO_C_EAU_KG_M3 = 322.0
B_IAPWS = (1.99274064, 1.09965342, -0.510839303, -1.75493479, -45.5170352, -6.74694450e5)

@dataclass(frozen=True)
class Parametres:
    """Entrées de procédé et propriétés, avec unités explicites."""
    debit_alimentation_kg_h: float = 1000.0
    fraction_h3bo3: float = 0.15
    fraction_na2so4: float = 0.01
    temperature_alimentation_C: float = 80.0
    eau_evaporee_kg_h: float = 400.0
    pression_entree_kPa_abs: float = 101.325
    temperature_finale_C: float = 20.0
    porosite_gateau: float = 0.40
    densite_cristaux_kg_m3: float = 1435.0
    cp_eau_kJ_kg_K: float = 4.18
    cp_solutes_kJ_kg_K: float = 1.39
    chaleur_latente_kJ_kg: float = 2257.0
    chaleur_cristallisation_kJ_mol: float = 22.0
    masse_molaire_h3bo3_g_mol: float = 61.83
    U_evaporateur_W_m2_K: float = 1500.0
    temperature_vapeur_chauffage_C: float = 133.5
    U_refroidisseur_W_m2_K: float = 500.0
    temperature_eau_refroidissement_entree_C: float = 10.0
    temperature_eau_refroidissement_sortie_C: float = 15.0

def solubilite_g_100g_eau(temperature_C: float) -> float:
    """Interpolation linéaire; refuse les températures hors du tableau."""
    pts = SOLUBILITE_G_100G_EAU
    if not pts[0][0] <= temperature_C <= pts[-1][0]:
        raise ValueError(f"Température {temperature_C:g} °C hors du tableau de solubilité ({pts[0][0]}–{pts[-1][0]} °C).")
    for (t0, s0), (t1, s1) in zip(pts, pts[1:]):
        if t0 <= temperature_C <= t1:
            return s0 + (s1 - s0) * (temperature_C - t0) / (t1 - t0)
    return pts[-1][1]

def pression_saturation_eau_kPa(temperature_C: float) -> float:
    """Pression de saturation de l'eau (kPa abs), relation auxiliaire IAPWS-95."""
    T = temperature_C + 273.15
    tau = 1.0 - T / TC_EAU_K
    # Tolérance numérique : 0,01 °C + 273,15 peut s'arrondir juste sous 273,16 K.
    if not 273.15 <= T <= TC_EAU_K:
        raise ValueError("La corrélation IAPWS de saturation exige 0,01 °C ≤ T ≤ 373,946 °C.")
    a = A_IAPWS
    polynome = a[0]*tau + a[1]*tau**1.5 + a[2]*tau**3 + a[3]*tau**3.5 + a[4]*tau**4 + a[5]*tau**7.5
    return PC_EAU_KPA * exp(TC_EAU_K / T * polynome)

def densite_eau_saturee_kg_m3(temperature_C: float) -> float:
    """Densité de l'eau liquide saturée (kg/m³), IAPWS; proxy de la liqueur."""
    T = temperature_C + 273.15
    theta = 1.0 - T / TC_EAU_K
    if not 273.15 <= T <= TC_EAU_K:
        raise ValueError("La corrélation de densité IAPWS exige 0,01 °C ≤ T ≤ 373,946 °C.")
    b = B_IAPWS
    ratio = (1 + b[0]*theta**(1/3) + b[1]*theta**(2/3) + b[2]*theta**(5/3)
             + b[3]*theta**(16/3) + b[4]*theta**(43/3) + b[5]*theta**(110/3))
    return RHO_C_EAU_KG_M3 * ratio

def temperature_ebullition_solution_C(pression_kPa_abs, eau_liquide_kg_h,
                                       h3bo3_liquide_kg_h, na2so4_liquide_kg_h,
                                       masse_molaire_h3bo3_g_mol=61.83):
    """Point de bulle idéal : P = x_eau * Psat_eau(T), solutés non volatils."""
    if pression_kPa_abs <= 0:
        raise ValueError("La pression du flux doit être positive et absolue (kPa).")
    if eau_liquide_kg_h <= 0:
        raise ValueError("Il faut de l'eau liquide pour calculer le point de bulle.")
    n_eau = eau_liquide_kg_h * 1000.0 / MM_EAU_G_MOL
    n_acide = h3bo3_liquide_kg_h * 1000.0 / masse_molaire_h3bo3_g_mol
    n_sulfate = na2so4_liquide_kg_h * 1000.0 / MM_NA2SO4_G_MOL
    x_eau = n_eau / (n_eau + n_acide + n_sulfate)
    p_eau = pression_kPa_abs / x_eau
    if not pression_saturation_eau_kPa(0.01) <= p_eau < PC_EAU_KPA:
        raise ValueError("La pression requise sort du domaine liquide-vapeur IAPWS de l'eau.")
    bas, haut = 0.01, 373.946
    for _ in range(90):
        milieu = (bas + haut) / 2
        if pression_saturation_eau_kPa(milieu) < p_eau:
            bas = milieu
        else:
            haut = milieu
    return (bas + haut) / 2

def _dtlm(dt1, dt2, nom):
    if dt1 <= 0 or dt2 <= 0:
        raise ValueError(f"Écarts terminaux non positifs dans le {nom}; vérifie les températures.")
    return dt1 if isclose(dt1, dt2, rel_tol=1e-12) else (dt1-dt2)/log(dt1/dt2)

def _preparer(p):
    if p.debit_alimentation_kg_h <= 0:
        raise ValueError("Le débit F doit être positif (kg/h).")
    if min(p.fraction_h3bo3, p.fraction_na2so4) < 0 or p.fraction_h3bo3+p.fraction_na2so4 > 1:
        raise ValueError("Fractions massiques incohérentes : positives et somme ≤ 100 %.")
    if p.eau_evaporee_kg_h < 0:
        raise ValueError("L'eau évaporée ne peut pas être négative.")
    if not 0 <= p.porosite_gateau < 1:
        raise ValueError("La porosité du gâteau doit être entre 0 inclus et 1 exclu.")
    if p.densite_cristaux_kg_m3 <= 0:
        raise ValueError("La densité des cristaux doit être positive (kg/m³).")
    F = p.debit_alimentation_kg_h
    ma, ms = F*p.fraction_h3bo3, F*p.fraction_na2so4
    me = F-ma-ms
    wl = me-p.eau_evaporee_kg_h
    if p.eau_evaporee_kg_h > me:
        raise ValueError(f"L'évaporation dépasse l'eau alimentée ({me:.3f} kg/h).")
    if wl <= 0:
        raise ValueError("Il ne reste pas d'eau liquide après évaporation.")
    teb = temperature_ebullition_solution_C(p.pression_entree_kPa_abs, wl, ma, ms, p.masse_molaire_h3bo3_g_mol)
    solubilite_g_100g_eau(p.temperature_finale_C)
    if teb <= p.temperature_alimentation_C:
        raise ValueError("Le point de bulle calculé doit dépasser la température d'alimentation.")
    if teb <= p.temperature_finale_C:
        raise ValueError("La température finale doit être inférieure au point de bulle calculé.")
    if min(p.cp_eau_kJ_kg_K,p.cp_solutes_kJ_kg_K,p.masse_molaire_h3bo3_g_mol,p.U_evaporateur_W_m2_K,p.U_refroidisseur_W_m2_K) <= 0:
        raise ValueError("Cp, masse molaire et U doivent être positifs.")
    if min(p.chaleur_latente_kJ_kg,p.chaleur_cristallisation_kJ_mol) < 0:
        raise ValueError("Les chaleurs ne peuvent pas être négatives.")
    if p.temperature_vapeur_chauffage_C <= teb:
        raise ValueError("La vapeur de chauffe doit dépasser le point de bulle calculé.")
    if not p.temperature_eau_refroidissement_entree_C < p.temperature_eau_refroidissement_sortie_C < teb:
        raise ValueError("Il faut T eau entrée < T eau sortie < T cristalliseur entrée.")
    if p.temperature_eau_refroidissement_entree_C >= p.temperature_finale_C:
        raise ValueError("En contre-courant, l'eau entrée doit être plus froide que la sortie procédé.")
    return me, ma, ms, wl, teb

def calculer(p=None):
    """Bilans matière/énergie, point de bulle et rétention par gâteau saturé."""
    p = p or Parametres()
    me, ma, ms, wl, teb = _preparer(p)
    F, V = p.debit_alimentation_kg_h, p.eau_evaporee_kg_h
    mc = F-V
    S = solubilite_g_100g_eau(p.temperature_finale_C)
    ad = min(ma, S/100*wl)
    C = max(0.0, ma-ad)
    ml0 = wl+ad+ms

    # Cake saturé : V_pores/V_solides=epsilon/(1-epsilon).
    rho_liquide = densite_eau_saturee_kg_m3(p.temperature_finale_C)
    volume_solides = C/p.densite_cristaux_kg_m3
    volume_pores = volume_solides*p.porosite_gateau/(1-p.porosite_gateau)
    retenue = rho_liquide*volume_pores
    ratio_retenue = retenue/C if C else 0.0
    if retenue > ml0+1e-12:
        raise ValueError("Le volume de pores calculé dépasse les eaux mères disponibles.")
    xa, xs, xw = (ad/ml0, ms/ml0, wl/ml0) if ml0 else (0.0,0.0,0.0)
    ar, sr, wr = retenue*xa, retenue*xs, retenue*xw
    wet = C+retenue
    acide_prod, sulfate_prod = C+ar, sr
    ml = ml0-retenue
    rendement = 100*acide_prod/ma if ma else 0.0
    purete = 100*acide_prod/(acide_prod+sulfate_prod) if acide_prod+sulfate_prod else 0.0

    cp_feed = (me*p.cp_eau_kJ_kg_K+(ma+ms)*p.cp_solutes_kJ_kg_K)/F
    cp_conc = (wl*p.cp_eau_kJ_kg_K+(ma+ms)*p.cp_solutes_kJ_kg_K)/mc if mc else p.cp_eau_kJ_kg_K
    qes = F*cp_feed*(teb-p.temperature_alimentation_C)/3600
    qel = V*p.chaleur_latente_kJ_kg/3600
    qe = qes+qel
    qcr = C*1000/p.masse_molaire_h3bo3_g_mol*p.chaleur_cristallisation_kJ_mol/3600
    qrs = mc*cp_conc*(teb-p.temperature_finale_C)/3600
    qr = qrs+qcr
    de = _dtlm(p.temperature_vapeur_chauffage_C-teb,p.temperature_vapeur_chauffage_C-p.temperature_alimentation_C,"évaporateur")
    dr = _dtlm(teb-p.temperature_eau_refroidissement_sortie_C,p.temperature_finale_C-p.temperature_eau_refroidissement_entree_C,"refroidisseur")
    ae = qe*1000/(p.U_evaporateur_W_m2_K*de)
    arsurf = qr*1000/(p.U_refroidisseur_W_m2_K*dr)
    courants = [
      {"Courant":"Alimentation","Total (kg/h)":F,"Eau (kg/h)":me,"H3BO3 (kg/h)":ma,"Na2SO4 (kg/h)":ms},
      {"Courant":"Vapeur évaporée","Total (kg/h)":V,"Eau (kg/h)":V,"H3BO3 (kg/h)":0.0,"Na2SO4 (kg/h)":0.0},
      {"Courant":"Solution concentrée chaude","Total (kg/h)":mc,"Eau (kg/h)":wl,"H3BO3 (kg/h)":ma,"Na2SO4 (kg/h)":ms},
      {"Courant":"Cristaux secs théoriques","Total (kg/h)":C,"Eau (kg/h)":0.0,"H3BO3 (kg/h)":C,"Na2SO4 (kg/h)":0.0},
      {"Courant":"Liqueur retenue","Total (kg/h)":retenue,"Eau (kg/h)":wr,"H3BO3 (kg/h)":ar,"Na2SO4 (kg/h)":sr},
      {"Courant":"Produit humide","Total (kg/h)":wet,"Eau (kg/h)":wr,"H3BO3 (kg/h)":acide_prod,"Na2SO4 (kg/h)":sr},
      {"Courant":"Eaux mères purgées","Total (kg/h)":ml,"Eau (kg/h)":wl-wr,"H3BO3 (kg/h)":ad-ar,"Na2SO4 (kg/h)":ms-sr},
    ]
    nwater = wl/MM_EAU_G_MOL
    xwater = nwater/(nwater+ma/p.masse_molaire_h3bo3_g_mol+ms/MM_NA2SO4_G_MOL)
    return {
      "parametres":p,"temperature_ebullition_C":teb,
      "pression_eau_saturation_kPa":p.pression_entree_kPa_abs/xwater,
      "densite_liqueur_approchee_kg_m3":rho_liquide,"volume_pores_gateau_m3_h":volume_pores,
      "liqueur_retenue_kg_h":retenue,"retention_kg_par_kg_cristal":ratio_retenue,
      "porosite_gateau":p.porosite_gateau,"solubilite_finale_g_100g_eau":S,
      "eau_alimentee_kg_h":me,"eau_liquide_kg_h":wl,"concentre_kg_h":mc,
      "acide_alimente_kg_h":ma,"sulfate_alimente_kg_h":ms,"acide_dissous_kg_h":ad,
      "cristaux_secs_kg_h":C,"liqueur_avant_retention_kg_h":ml0,
      "cristaux_humides_kg_h":wet,"eaux_meres_sortie_kg_h":ml,
      "acide_produit_kg_h":acide_prod,"sulfate_produit_kg_h":sulfate_prod,
      "rendement_pct":rendement,"purete_seche_pct":purete,
      "q_sensible_evaporateur_kW":qes,"q_latent_evaporateur_kW":qel,"q_evaporateur_kW":qe,
      "q_sensible_refroidisseur_kW":qrs,"q_cristallisation_kW":qcr,"q_refroidisseur_kW":qr,
      "dtlm_evaporateur_K":de,"dtlm_refroidisseur_K":dr,
      "surface_evaporateur_m2":ae,"surface_refroidisseur_m2":arsurf,"courants":courants,
    }

def rendement_pour_temperature(temperature_finale_C,p=None):
    """Rendement H3BO3 (%) selon la température finale."""
    return calculer(replace(p or Parametres(),temperature_finale_C=temperature_finale_C))["rendement_pct"]

def rendement_pour_evaporation(eau_evaporee_kg_h,p=None):
    """Rendement H3BO3 (%) selon l'eau évaporée."""
    return calculer(replace(p or Parametres(),eau_evaporee_kg_h=eau_evaporee_kg_h))["rendement_pct"]
