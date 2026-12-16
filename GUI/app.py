"""Application Streamlit du groupe 08."""
from dataclasses import replace
from io import StringIO
from pathlib import Path
import sys
import pandas as pd
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "Python"))
from cristallisation import (
    Parametres, SOLUBILITE_G_100G_EAU, calculer,
)

st.set_page_config(page_title="Cristallisation H3BO3", page_icon="🧪", layout="wide")
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
:root { --ink:#102a43; --muted:#52677d; --blue:#176b87; --teal:#36b7a5; --amber:#f2a541; }
.stApp { background: linear-gradient(180deg,#f3f8fb 0%,#ffffff 40%); color:var(--ink); }
html, body, [class*="css"] { font-family:'DM Sans',sans-serif; }
h1,h2,h3 { font-family:'Manrope',sans-serif; color:var(--ink); letter-spacing:-.025em; }
.hero { padding:1.45rem 1.8rem; border-radius:22px; color:white;
  background:linear-gradient(115deg,#123b59 0%,#176b87 57%,#36a99e 100%);
  box-shadow:0 14px 34px rgba(18,59,89,.17); margin:0 0 1rem; }
.hero h1 { color:white; margin:.2rem 0 .25rem; font-size:2.05rem; }
.hero p { color:#e3f4f5; margin:0; font-size:1.02rem; }
.eyebrow { text-transform:uppercase; letter-spacing:.16em; font-weight:700; font-size:.73rem; color:#bdece5; }
.flow { display:flex; align-items:stretch; gap:.55rem; margin:.85rem 0 1.2rem; }
.step { flex:1; text-align:center; padding:.78rem .55rem; border:1px solid #dbe8ee;
  border-radius:14px; background:#fff; box-shadow:0 4px 13px rgba(16,42,67,.04); }
.step b { display:block; color:#176b87; font-size:.9rem; }
.step span { color:#60778b; font-size:.77rem; }
.arrow { align-self:center; color:#36a99e; font-size:1.35rem; font-weight:700; }
[data-testid="stMetric"] { background:white; padding:1rem 1.05rem; border:1px solid #dfebef;
  border-radius:16px; box-shadow:0 7px 20px rgba(16,42,67,.055); }
[data-testid="stMetricLabel"] { color:#52677d; }
[data-testid="stMetricValue"] { color:#123b59; font-family:'Manrope',sans-serif; }
[data-testid="stTabs"] button { font-weight:700; }
.stAlert { border-radius:14px; }
@media (max-width: 800px) { .flow { flex-wrap:wrap; } .arrow { display:none; } .step { min-width:28%; } }
</style>
<div class="hero">
  <div class="eyebrow">Groupe 08 · Génie des procédés</div>
  <h1>Acide borique de haute pureté</h1>
  <p>Évaporation, cristallisation par refroidissement et séparation solide-liquide</p>
</div>
<div class="flow">
  <div class="step"><b>01 · Alimentation</b><span>Solution aqueuse</span></div><div class="arrow">›</div>
  <div class="step"><b>02 · Évaporation</b><span>Concentration</span></div><div class="arrow">›</div>
  <div class="step"><b>03 · Refroidissement</b><span>Sursaturation</span></div><div class="arrow">›</div>
  <div class="step"><b>04 · Cristallisation</b><span>H₃BO₃ solide</span></div><div class="arrow">›</div>
  <div class="step"><b>05 · Filtration & séchage</b><span>Produit final</span></div>
</div>
""", unsafe_allow_html=True)
st.caption("Modèle Python simplifié · pression d’entrée réglable · point de bulle estimé par Raoult idéal")
mode_presentation = st.toggle("Mode présentation", help="Masque les réglages latéraux pour projeter les résultats.")
if mode_presentation:
    st.markdown("<style>[data-testid='stSidebar']{display:none}</style>", unsafe_allow_html=True)

with st.sidebar:
    st.header("Procédé")
    F = st.number_input("Alimentation F (kg/h)", min_value=0.01, value=1000.0, step=50.0)
    xa = st.number_input("H3BO3 (% massique)", min_value=0.0, max_value=100.0, value=15.0, step=0.5)
    xs = st.number_input("Na2SO4 (% massique)", min_value=0.0, max_value=100.0, value=1.0, step=0.5)
    ta = st.number_input("Température alimentation (°C)", value=80.0)
    pression = st.number_input("Pression du flux d'entrée (kPa absolus)", min_value=0.01, value=101.325, step=5.0)
    V = st.number_input("Eau évaporée (kg/h)", min_value=0.0, value=400.0, step=20.0)
    tf = st.number_input("Température finale (°C)", value=20.0)
    with st.expander("Séparation solide-liquide"):
        porosite = st.number_input("Porosité du gâteau filtré (-)", min_value=0.0, max_value=0.95, value=0.40, step=0.05)
        rho_cristaux = st.number_input("Densité H3BO3 cristallin (kg/m³)", min_value=1.0, value=1435.0, step=10.0)
        st.caption("La rétention est calculée par le volume des pores; le gâteau est supposé saturé.")
    with st.expander("Propriétés et échangeurs"):
        cpw = st.number_input("Cp eau (kJ/(kg·K))", min_value=0.01, value=4.18)
        cps = st.number_input("Cp solutés (kJ/(kg·K))", min_value=0.01, value=1.39)
        lv = st.number_input("Chaleur latente (kJ/kg)", min_value=0.0, value=2257.0)
        qcr = st.number_input("Chaleur cristallisation (kJ/mol)", min_value=0.0, value=22.0)
        mm = st.number_input("Masse molaire H3BO3 (g/mol)", min_value=0.01, value=61.83)
        ue = st.number_input("U évaporateur (W/(m²·K))", min_value=0.01, value=1500.0)
        tv = st.number_input("Vapeur de chauffe (°C)", value=133.5)
        ur = st.number_input("U refroidisseur (W/(m²·K))", min_value=0.01, value=500.0)
        tei = st.number_input("Eau refroidissement entrée (°C)", value=10.0)
        teo = st.number_input("Eau refroidissement sortie (°C)", value=15.0)

p = Parametres(
    debit_alimentation_kg_h=F, fraction_h3bo3=xa/100.0, fraction_na2so4=xs/100.0,
    temperature_alimentation_C=ta, eau_evaporee_kg_h=V,
    pression_entree_kPa_abs=pression, temperature_finale_C=tf,
    porosite_gateau=porosite, densite_cristaux_kg_m3=rho_cristaux,
    cp_eau_kJ_kg_K=cpw, cp_solutes_kJ_kg_K=cps,
    chaleur_latente_kJ_kg=lv, chaleur_cristallisation_kJ_mol=qcr,
    masse_molaire_h3bo3_g_mol=mm, U_evaporateur_W_m2_K=ue,
    temperature_vapeur_chauffage_C=tv, U_refroidisseur_W_m2_K=ur,
    temperature_eau_refroidissement_entree_C=tei,
    temperature_eau_refroidissement_sortie_C=teo,
)
try:
    r = calculer(p)
except ValueError as exc:
    st.error(f"Entrées invalides : {exc}")
    st.stop()

tab_resultats, tab_analyse, tab_aspen = st.tabs(["📊 Résultats", "📈 Analyse du procédé", "🧪 Cas Aspen"])

streams = pd.DataFrame(r["courants"])
with tab_resultats:
    st.subheader("Résultats clés du modèle Python")
    st.caption("Estimations du modèle simplifié · à distinguer des sorties Aspen Plus")
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Cristaux humides", f"{r['cristaux_humides_kg_h']:.1f} kg/h")
    c2.metric("Rendement H₃BO₃", f"{r['rendement_pct']:.1f} %")
    c3.metric("Pureté sèche", f"{r['purete_seche_pct']:.2f} %")
    c4.metric("Cristaux secs théoriques", f"{r['cristaux_secs_kg_h']:.1f} kg/h")
    c5.metric("Point de bulle estimé", f"{r['temperature_ebullition_C']:.1f} °C")
    st.subheader("Bilan des équipements")
    energie = pd.DataFrame([
        {"Équipement": "Évaporateur", "Q (kW)": r["q_evaporateur_kW"], "DTLM (K)": r["dtlm_evaporateur_K"], "Surface (m²)": r["surface_evaporateur_m2"]},
        {"Équipement": "Refroidisseur-cristalliseur", "Q (kW)": r["q_refroidisseur_kW"], "DTLM (K)": r["dtlm_refroidisseur_K"], "Surface (m²)": r["surface_refroidisseur_m2"]},
    ])
    st.dataframe(energie.style.format({"Q (kW)": "{:.2f}", "DTLM (K)": "{:.2f}", "Surface (m²)": "{:.2f}"}), width="stretch", hide_index=True)
    with st.expander("Détail des hypothèses et bilans"):
        st.write(f"Pression absolue entrée/évaporateur supposée constante : {pression:.3f} kPa.")
        st.write(f"Point de bulle calculé par Raoult idéal : {r['temperature_ebullition_C']:.3f} °C.")
        st.write(f"Solubilité à {tf:g} °C : {r['solubilite_finale_g_100g_eau']:.3f} g H₃BO₃/100 g eau.")
        st.caption("Masse sèche théorique avant le lavage et le flash de séchage configurés dans Aspen.")
        st.write(f"Liqueur retenue : {r['liqueur_retenue_kg_h']:.2f} kg/h ({r['retention_kg_par_kg_cristal']:.3f} kg/kg de cristaux secs).")
        st.write(f"Gâteau : porosité ε={porosite:.2f}; volume des pores {r['volume_pores_gateau_m3_h']:.4f} m³/h; densité liquide approchée {r['densite_liqueur_approchee_kg_m3']:.1f} kg/m³.")
        st.write(f"Évaporateur : sensible {r['q_sensible_evaporateur_kW']:.2f} kW + évaporation {r['q_latent_evaporateur_kW']:.2f} kW.")
        st.write(f"Refroidisseur : sensible {r['q_sensible_refroidisseur_kW']:.2f} kW + cristallisation {r['q_cristallisation_kW']:.2f} kW.")
        st.warning("Raoult idéal traite les solutés comme non volatils et non dissociés. La liqueur est supposée saturer les pores du gâteau.")
    st.subheader("Débits des courants")
    st.dataframe(streams, width="stretch", hide_index=True)
    csv = StringIO()
    streams.to_csv(csv, sep=";", decimal=",", index=False)
    st.download_button("⬇️ Exporter les courants en CSV", csv.getvalue().encode("utf-8-sig"), "courants_cristallisation.csv", "text/csv")

with tab_analyse:
    st.subheader("Comment les conditions influencent le procédé")
    gauche, droite = st.columns(2)
    with gauche:
        sol = pd.DataFrame(SOLUBILITE_G_100G_EAU, columns=["Température (°C)", "Solubilité (g/100 g eau)"])
        st.caption("Profil Aspen (base solvant), converti en g H₃BO₃/100 g d'eau; interpolation linéaire.")
        st.line_chart(sol, x="Température (°C)", y="Solubilité (g/100 g eau)")
    with droite:
        temperatures = list(range(0, 104, 2))
        rendements_t = []
        for temperature in temperatures:
            try:
                rendements_t.append(calculer(replace(p, temperature_finale_C=float(temperature)))["rendement_pct"])
            except ValueError:
                rendements_t.append(float("nan"))
        courbe_t = pd.DataFrame({"Température finale (°C)": temperatures, "Rendement (%)": rendements_t})
        st.caption("Rendement théorique selon la température finale choisie.")
        st.line_chart(courbe_t, x="Température finale (°C)", y="Rendement (%)")
    eau_disponible = F * (1.0 - xa/100.0 - xs/100.0)
    vs = [eau_disponible*i/40 for i in range(41)]
    rendements_v = []
    for debit_evap in vs:
        try:
            rendements_v.append(calculer(replace(p, eau_evaporee_kg_h=debit_evap))["rendement_pct"])
        except ValueError:
            rendements_v.append(float("nan"))
    st.caption("Rendement théorique selon le débit d'eau évaporée; le point sans eau liquide est non calculable.")
    st.line_chart(pd.DataFrame({"Eau évaporée (kg/h)": vs, "Rendement (%)": rendements_v}), x="Eau évaporée (kg/h)", y="Rendement (%)")

with tab_aspen:
    st.subheader("Configuration Aspen Plus fournie")
    st.caption("Spécifications lues dans Aspen/Acide_Borique_G08.bkp · ce ne sont pas des résultats calculés.")
    cas_aspen = pd.DataFrame([
        {"Bloc / courant": "ALIM", "Spécification Aspen": "1000 kg/h; 80 °C; 1 atm; H₃BO₃ 15 %; Na₂SO₄ 1 %; eau 84 %"},
        {"Bloc / courant": "SEPAR01", "Spécification Aspen": "Flash à 80 °C et 1 atm; objectif DEBITEV : 400 kg/h d'eau évaporée"},
        {"Bloc / courant": "B4", "Spécification Aspen": "Refroidissement avant cristallisation; condition de sortie à vérifier"},
        {"Bloc / courant": "CRSTLZER", "Spécification Aspen": "Cristallisation à 20 °C et 1 atm; HYDRO-02 vers cristaux HYDRO-01"},
        {"Bloc / courant": "FILTRE", "Spécification Aspen": "SOLID-SPLIT = 0,99; SOLID-LOAD = 0,00338; FLUID-LOAD = 0,055"},
        {"Bloc / courant": "LAVEUR", "Spécification Aspen": "Eau de lavage : 1 kg/h à 10 °C et 1 atm"},
        {"Bloc / courant": "FLASH2 aval", "Spécification Aspen": "Flash à 110 °C et 1 atm; humidité et risque de déshydratation à vérifier"},
        {"Bloc / courant": "Thermodynamique", "Spécification Aspen": "ELECNRTL avec chimie globale"},
    ])
    st.dataframe(cas_aspen, width="stretch", hide_index=True)
    st.info("À vérifier : après évaporation, le bilan nominal donne 150 kg/h de H₃BO₃ pour 440 kg/h d'eau, soit 34,1 g/100 g d'eau. Le profil indique 23,7 g/100 g à 80 °C; une sursaturation en amont du cristalliseur est possible selon la sortie de B4.")
    st.warning("L'application n'appelle pas Aspen et ne reproduit pas ELECNRTL, le filtre, le lavage ou le flash de séchage. Les chiffres présentés sont des résultats Python simplifiés; ils ne valident pas le produit Aspen. Le flash à 110 °C ne garantit pas à lui seul du H₃BO₃ sec.")
