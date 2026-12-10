"""Bilans simplifiés du procédé. Débits kg/h, températures °C, puissances kW."""
from dataclasses import dataclass, replace
from math import isclose, log

# Solubilité en g H3BO3 / 100 g eau; données fournies dans le sujet.
SOLUBILITE_G_100G_EAU = ((0,2.77),(10,3.65),(20,4.87),(25,5.74),(30,6.77),(40,8.90),(50,11.39),(60,14.89),(80,23.54),(87.5,28),(100,38),(103.3,41.38))

@dataclass(frozen=True)
class Parametres:
    """Entrées du procédé et propriétés avec unités explicites."""
    debit_alimentation_kg_h: float = 1000.0
    fraction_h3bo3: float = 0.15
    fraction_na2so4: float = 0.01
    temperature_alimentation_C: float = 80.0
    eau_evaporee_kg_h: float = 400.0
    temperature_ebullition_C: float = 102.7
    temperature_finale_C: float = 20.0
    retention_liqueur_kg_par_kg_cristal: float = 0.055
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
    """Interpolation linéaire de la table fournie; rejette le hors-domaine."""
    pts = SOLUBILITE_G_100G_EAU
    if not pts[0][0] <= temperature_C <= pts[-1][0]:
        raise ValueError(f"Température {temperature_C:g} °C hors du tableau ({pts[0][0]}–{pts[-1][0]} °C).")
    for (t0,s0),(t1,s1) in zip(pts,pts[1:]):
        if t0 <= temperature_C <= t1:
            return s0 + (s1-s0)*(temperature_C-t0)/(t1-t0)
    return pts[-1][1]

def _dtlm(a: float,b: float,nom: str) -> float:
    if a <= 0 or b <= 0:
        raise ValueError(f"Écarts terminaux non positifs dans le {nom}; vérifie les températures.")
    return a if isclose(a,b,rel_tol=1e-12) else (a-b)/log(a/b)

def _valider(p: Parametres) -> None:
    if p.debit_alimentation_kg_h <= 0:
        raise ValueError("Le débit F doit être positif (kg/h).")
    if min(p.fraction_h3bo3,p.fraction_na2so4) < 0 or p.fraction_h3bo3+p.fraction_na2so4 > 1:
        raise ValueError("Fractions massiques incohérentes : elles doivent être positives et leur somme ≤ 100 %.")
    if p.eau_evaporee_kg_h < 0 or p.retention_liqueur_kg_par_kg_cristal < 0:
        raise ValueError("Évaporation et rétention doivent être positives.")
    for t in (p.temperature_alimentation_C,p.temperature_ebullition_C,p.temperature_finale_C):
        solubilite_g_100g_eau(t)
    if p.temperature_ebullition_C <= p.temperature_alimentation_C or p.temperature_ebullition_C <= p.temperature_finale_C:
        raise ValueError("L'ébullition doit être plus chaude que l'alimentation et la température finale.")
    eau = p.debit_alimentation_kg_h*(1-p.fraction_h3bo3-p.fraction_na2so4)
    acide = p.debit_alimentation_kg_h*p.fraction_h3bo3
    if p.eau_evaporee_kg_h > eau:
        raise ValueError(f"V dépasse l'eau alimentée ({eau:.3f} kg/h).")
    wl = eau-p.eau_evaporee_kg_h
    capacite = solubilite_g_100g_eau(p.temperature_ebullition_C)/100*wl
    if acide > capacite+1e-10:
        raise ValueError(f"L'évaporation ferait cristalliser dans l'évaporateur : H3BO3 alimenté {acide:.3f} kg/h > capacité {capacite:.3f} kg/h à l'ébullition.")
    positifs=(p.cp_eau_kJ_kg_K,p.cp_solutes_kJ_kg_K,p.masse_molaire_h3bo3_g_mol,p.U_evaporateur_W_m2_K,p.U_refroidisseur_W_m2_K)
    if min(positifs)<=0 or min(p.chaleur_latente_kJ_kg,p.chaleur_cristallisation_kJ_mol)<0:
        raise ValueError("Cp, masse molaire et U doivent être positifs; chaleurs non négatives.")
    if p.temperature_vapeur_chauffage_C<=p.temperature_ebullition_C:
        raise ValueError("La vapeur de chauffe doit être plus chaude que le liquide.")
    if not p.temperature_eau_refroidissement_entree_C < p.temperature_eau_refroidissement_sortie_C < p.temperature_ebullition_C:
        raise ValueError("Il faut T eau entrée < T eau sortie < T cristalliseur entrée.")
    if p.temperature_eau_refroidissement_entree_C>=p.temperature_finale_C:
        raise ValueError("En contre-courant, l'eau à l'entrée doit être plus froide que la sortie du procédé.")

def calculer(p: Parametres|None=None) -> dict:
    """Bilans matière/énergie et dimensions indicatives.

    Hypothèses : Na2SO4 reste soluble, cristaux anhydres de H3BO3, liqueur
    retenue de composition identique aux eaux mères.
    """
    p=p or Parametres(); _valider(p)
    F,V=p.debit_alimentation_kg_h,p.eau_evaporee_kg_h
    ma,ms=F*p.fraction_h3bo3,F*p.fraction_na2so4
    me=F-ma-ms; wl=me-V; mc=F-V
    S=solubilite_g_100g_eau(p.temperature_finale_C)
    ad=min(ma,S/100*wl); C=max(0.0,ma-ad)
    ml0=wl+ad+ms; retenue=p.retention_liqueur_kg_par_kg_cristal*C
    if retenue>ml0: raise ValueError("La liqueur retenue dépasse les eaux mères disponibles.")
    xa,xs,xw=(ad/ml0,ms/ml0,wl/ml0) if ml0 else (0,0,0)
    ar,sr,wr=retenue*xa,retenue*xs,retenue*xw
    produit=C+retenue; acide_prod=C+ar; sulfate_prod=sr; ml=ml0-retenue
    rendement=100*acide_prod/ma if ma else 0
    purete=100*acide_prod/(acide_prod+sulfate_prod) if acide_prod+sulfate_prod else 0
    cp_feed=(me*p.cp_eau_kJ_kg_K+(ma+ms)*p.cp_solutes_kJ_kg_K)/F
    cp_conc=(wl*p.cp_eau_kJ_kg_K+(ma+ms)*p.cp_solutes_kJ_kg_K)/mc if mc else p.cp_eau_kJ_kg_K
    qes=F*cp_feed*(p.temperature_ebullition_C-p.temperature_alimentation_C)/3600
    qel=V*p.chaleur_latente_kJ_kg/3600; qe=qes+qel
    qcr=C*1000/p.masse_molaire_h3bo3_g_mol*p.chaleur_cristallisation_kJ_mol/3600
    qrs=mc*cp_conc*(p.temperature_ebullition_C-p.temperature_finale_C)/3600
    qr=qrs+qcr
    de=_dtlm(p.temperature_vapeur_chauffage_C-p.temperature_ebullition_C,p.temperature_vapeur_chauffage_C-p.temperature_alimentation_C,"évaporateur")
    dr=_dtlm(p.temperature_ebullition_C-p.temperature_eau_refroidissement_sortie_C,p.temperature_finale_C-p.temperature_eau_refroidissement_entree_C,"refroidisseur")
    ae=qe*1000/(p.U_evaporateur_W_m2_K*de); arsurf=qr*1000/(p.U_refroidisseur_W_m2_K*dr)
    courants=[
      {"Courant":"Alimentation","Total (kg/h)":F,"Eau (kg/h)":me,"H3BO3 (kg/h)":ma,"Na2SO4 (kg/h)":ms},
      {"Courant":"Vapeur évaporée","Total (kg/h)":V,"Eau (kg/h)":V,"H3BO3 (kg/h)":0,"Na2SO4 (kg/h)":0},
      {"Courant":"Solution concentrée chaude","Total (kg/h)":mc,"Eau (kg/h)":wl,"H3BO3 (kg/h)":ma,"Na2SO4 (kg/h)":ms},
      {"Courant":"Cristaux secs théoriques","Total (kg/h)":C,"Eau (kg/h)":0,"H3BO3 (kg/h)":C,"Na2SO4 (kg/h)":0},
      {"Courant":"Liqueur retenue","Total (kg/h)":retenue,"Eau (kg/h)":wr,"H3BO3 (kg/h)":ar,"Na2SO4 (kg/h)":sr},
      {"Courant":"Produit humide","Total (kg/h)":produit,"Eau (kg/h)":wr,"H3BO3 (kg/h)":acide_prod,"Na2SO4 (kg/h)":sr},
      {"Courant":"Eaux mères purgées","Total (kg/h)":ml,"Eau (kg/h)":wl-wr,"H3BO3 (kg/h)":ad-ar,"Na2SO4 (kg/h)":ms-sr}]
    return {"parametres":p,"solubilite_finale_g_100g_eau":S,"eau_alimentee_kg_h":me,"eau_liquide_kg_h":wl,
      "concentre_kg_h":mc,"acide_alimente_kg_h":ma,"sulfate_alimente_kg_h":ms,"acide_dissous_kg_h":ad,
      "cristaux_secs_kg_h":C,"liqueur_avant_retention_kg_h":ml0,"liqueur_retenue_kg_h":retenue,
      "cristaux_humides_kg_h":produit,"eaux_meres_sortie_kg_h":ml,"acide_produit_kg_h":acide_prod,
      "sulfate_produit_kg_h":sulfate_prod,"rendement_pct":rendement,"purete_seche_pct":purete,
      "q_sensible_evaporateur_kW":qes,"q_latent_evaporateur_kW":qel,"q_evaporateur_kW":qe,
      "q_sensible_refroidisseur_kW":qrs,"q_cristallisation_kW":qcr,"q_refroidisseur_kW":qr,
      "dtlm_evaporateur_K":de,"dtlm_refroidisseur_K":dr,"surface_evaporateur_m2":ae,
      "surface_refroidisseur_m2":arsurf,"courants":courants}

def rendement_pour_temperature(temperature_finale_C:float,p:Parametres|None=None)->float:
    """Rendement H3BO3 (%) selon la température finale."""
    return calculer(replace(p or Parametres(),temperature_finale_C=temperature_finale_C))["rendement_pct"]

def rendement_pour_evaporation(eau_evaporee_kg_h:float,p:Parametres|None=None)->float:
    """Rendement H3BO3 (%) selon l'eau évaporée."""
    return calculer(replace(p or Parametres(),eau_evaporee_kg_h=eau_evaporee_kg_h))["rendement_pct"]
