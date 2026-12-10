"""Application Streamlit du groupe 08."""
from dataclasses import replace
from io import StringIO
from pathlib import Path
import sys
import pandas as pd
import streamlit as st

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"Python"))
from cristallisation import Parametres,SOLUBILITE_G_100G_EAU,calculer,solubilite_g_100g_eau

st.set_page_config(page_title="Cristallisation H3BO3",page_icon="🧪",layout="wide")
st.title("Production d'acide borique de haute pureté")
st.caption("Groupe 08 · Évaporation puis cristallisation par refroidissement")
st.write("Modèle simplifié de bilans stationnaires; les entrées sont modifiables.")
with st.sidebar:
    st.header("Procédé")
    F=st.number_input("Alimentation F (kg/h)",min_value=.01,value=1000.,step=50.)
    xa=st.number_input("H3BO3 (% massique)",min_value=0.,max_value=100.,value=15.,step=.5)
    xs=st.number_input("Na2SO4 (% massique)",min_value=0.,max_value=100.,value=1.,step=.5)
    ta=st.number_input("Température alimentation (°C)",value=80.)
    V=st.number_input("Eau évaporée (kg/h)",min_value=0.,value=400.,step=20.)
    teb=st.number_input("Température ébullition (°C)",value=102.7)
    tf=st.number_input("Température finale (°C)",value=20.)
    ret=st.number_input("Liqueur retenue (kg/kg cristaux secs)",min_value=0.,value=.055,step=.005,format="%.3f")
    with st.expander("Propriétés et échangeurs"):
        cpw=st.number_input("Cp eau (kJ/(kg·K))",min_value=.01,value=4.18)
        cps=st.number_input("Cp solutés (kJ/(kg·K))",min_value=.01,value=1.39)
        lv=st.number_input("Chaleur latente (kJ/kg)",min_value=0.,value=2257.)
        qcr=st.number_input("Chaleur cristallisation (kJ/mol)",min_value=0.,value=22.)
        mm=st.number_input("Masse molaire (g/mol)",min_value=.01,value=61.83)
        ue=st.number_input("U évaporateur (W/(m²·K))",min_value=.01,value=1500.)
        tv=st.number_input("Vapeur de chauffe (°C)",value=133.5)
        ur=st.number_input("U refroidisseur (W/(m²·K))",min_value=.01,value=500.)
        tei=st.number_input("Eau refroidissement entrée (°C)",value=10.)
        teo=st.number_input("Eau refroidissement sortie (°C)",value=15.)

p=Parametres(debit_alimentation_kg_h=F,fraction_h3bo3=xa/100,fraction_na2so4=xs/100,
 temperature_alimentation_C=ta,eau_evaporee_kg_h=V,temperature_ebullition_C=teb,temperature_finale_C=tf,
 retention_liqueur_kg_par_kg_cristal=ret,cp_eau_kJ_kg_K=cpw,cp_solutes_kJ_kg_K=cps,
 chaleur_latente_kJ_kg=lv,chaleur_cristallisation_kJ_mol=qcr,masse_molaire_h3bo3_g_mol=mm,
 U_evaporateur_W_m2_K=ue,temperature_vapeur_chauffage_C=tv,U_refroidisseur_W_m2_K=ur,
 temperature_eau_refroidissement_entree_C=tei,temperature_eau_refroidissement_sortie_C=teo)
try: r=calculer(p)
except ValueError as exc:
    st.error(f"Entrées invalides : {exc}")
    st.stop()

c1,c2,c3,c4=st.columns(4)
c1.metric("Cristaux humides",f"{r['cristaux_humides_kg_h']:.2f} kg/h")
c2.metric("Rendement H3BO3",f"{r['rendement_pct']:.2f} %")
c3.metric("Pureté sèche",f"{r['purete_seche_pct']:.3f} %")
c4.metric("Cristaux secs",f"{r['cristaux_secs_kg_h']:.2f} kg/h")
st.subheader("Courants")
streams=pd.DataFrame(r["courants"])
st.dataframe(streams,width="stretch",hide_index=True)
st.subheader("Puissances et surfaces")
energie=pd.DataFrame([
 {"Équipement":"Évaporateur","Q (kW)":r["q_evaporateur_kW"],"DTLM (K)":r["dtlm_evaporateur_K"],"Surface (m²)":r["surface_evaporateur_m2"]},
 {"Équipement":"Refroidisseur-cristalliseur","Q (kW)":r["q_refroidisseur_kW"],"DTLM (K)":r["dtlm_refroidisseur_K"],"Surface (m²)":r["surface_refroidisseur_m2"]}])
st.dataframe(energie.style.format({"Q (kW)":"{:.2f}","DTLM (K)":"{:.2f}","Surface (m²)":"{:.2f}"}),width="stretch",hide_index=True)
with st.expander("Détail et hypothèses"):
    st.write(f"Solubilité à {tf:g} °C : {r['solubilite_finale_g_100g_eau']:.3f} g H3BO3/100 g eau.")
    st.write(f"Évaporateur : sensible {r['q_sensible_evaporateur_kW']:.2f} kW + évaporation {r['q_latent_evaporateur_kW']:.2f} kW.")
    st.write(f"Refroidisseur : sensible {r['q_sensible_refroidisseur_kW']:.2f} kW + cristallisation {r['q_cristallisation_kW']:.2f} kW.")
    st.write("Hypothèses : sulfate dissous, cristaux secs anhydres, liqueur retenue à la composition des eaux mères. Pas de modèle d'activité, d'hydrates ou de cinétique.")

st.subheader("Graphiques")
g1,g2=st.columns(2)
with g1:
    sol=pd.DataFrame(SOLUBILITE_G_100G_EAU,columns=["Température (°C)","Solubilité (g/100 g eau)"])
    st.caption("Solubilité fournie, interpolation linéaire entre points.")
    st.line_chart(sol,x="Température (°C)",y="Solubilité (g/100 g eau)")
with g2:
    ts=list(range(0,104,2)); ys=[]
    for t in ts:
        try: ys.append(calculer(replace(p,temperature_finale_C=float(t)))["rendement_pct"])
        except ValueError: ys.append(float("nan"))
    st.caption("Rendement selon la température finale.")
    st.line_chart(pd.DataFrame({"Température finale (°C)":ts,"Rendement (%)":ys}),x="Température finale (°C)",y="Rendement (%)")

eau=F*(1-xa/100-xs/100); acid=F*xa/100
try: vmax=max(0.,min(eau,eau-acid/(solubilite_g_100g_eau(teb)/100)))
except ValueError: vmax=0.
vs=[vmax*i/40 for i in range(41)]; yv=[]
for v in vs:
    try: yv.append(calculer(replace(p,eau_evaporee_kg_h=v))["rendement_pct"])
    except ValueError: yv.append(float("nan"))
st.caption("Rendement selon l'eau évaporée; plage limitée à l'absence de cristallisation dans l'évaporateur.")
st.line_chart(pd.DataFrame({"Eau évaporée (kg/h)":vs,"Rendement (%)":yv}),x="Eau évaporée (kg/h)",y="Rendement (%)")

st.subheader("Comparaison avec les repères DWSIM fournis")
comp=pd.DataFrame([
 {"Courant":"Vapeur","Python (kg/h)":V,"DWSIM fourni (kg/h)":399.3},
 {"Courant":"Concentré","Python (kg/h)":r["concentre_kg_h"],"DWSIM fourni (kg/h)":600.7},
 {"Courant":"Cristaux humides","Python (kg/h)":r["cristaux_humides_kg_h"],"DWSIM fourni (kg/h)":135.0},
 {"Courant":"Eaux mères","Python (kg/h)":r["eaux_meres_sortie_kg_h"],"DWSIM fourni (kg/h)":465.7}])
comp["Écart (kg/h)"]=comp["Python (kg/h)"]-comp["DWSIM fourni (kg/h)"]
st.dataframe(comp.style.format({"Python (kg/h)":"{:.2f}","DWSIM fourni (kg/h)":"{:.2f}","Écart (kg/h)":"{:+.2f}"}),width="stretch",hide_index=True)
st.info("Ces valeurs DWSIM sont un repère, non une simulation reliée. Elles utilisent 399,3 kg/h de vapeur contre 400 kg/h ici; comparer à entrées identiques.")
csv=StringIO(); streams.to_csv(csv,sep=";",decimal=",",index=False)
st.download_button("Télécharger les courants en CSV",csv.getvalue().encode("utf-8-sig"),"courants_cristallisation.csv","text/csv")
