import streamlit as st
import pandas as pd
import feedparser
import requests
from datetime import datetime

# ============================================================
# CONFIGURATION
# ============================================================
st.set_page_config(
    page_title="Tout_Politique",
    page_icon="🗳️",
    layout="wide"
)

# ============================================================
# DESIGN
# ============================================================
st.markdown("""
<style>
.stApp { background-color: #f3f5f9; }
h1 { color: #17365d; }
h2, h3 { color: #234d70; }
div[data-testid="stMetric"] {
    background: white;
    border: 1px solid #e3e8ef;
    padding: 14px;
    border-radius: 12px;
}
</style>
""", unsafe_allow_html=True)

# ============================================================
# SOURCES D'ACTUALITES
# ============================================================
FLUX = {
    "Vie publique – Actualités": "https://www.vie-publique.fr/actualites-feeds.xml",
    "Vie publique – Lois": "https://www.vie-publique.fr/lois-feeds.xml",
    "Vie publique – Discours": "https://www.vie-publique.fr/discours-feeds.xml",
    "Vie publique – Rapports": "https://www.vie-publique.fr/rapports-feeds.xml",
    "Le Parisien – Politique": "https://feeds.leparisien.fr/leparisien/rss/politique",
    "Le Figaro – Politique": "https://www.lefigaro.fr/rss/figaro_politique.xml",
    "Le Figaro – Le Scan Politique": "https://www.lefigaro.fr/rss/figaro_politique_le-scan.xml",
    "Le Monde – À la une": "https://www.lemonde.fr/rss/une.xml",
}

@st.cache_data(ttl=900)
def recuperer_actualites(url):
    # Certains sites refusent les requêtes sans User-Agent.
    reponse = requests.get(
        url,
        headers={"User-Agent": "Mozilla/5.0 (compatible; ToutPolitique/1.0)"},
        timeout=15
    )
    reponse.raise_for_status()

    flux = feedparser.parse(reponse.content)
    articles = []
    for article in flux.entries[:20]:
        articles.append({
            "Titre": article.get("title", "Sans titre"),
            "Lien": article.get("link", ""),
            "Date": article.get("published", article.get("updated", "Date inconnue")),
            "Résumé": article.get("summary", "")
        })

    if not articles and getattr(flux, "bozo", False):
        raise ValueError("Le flux reçu n'est pas un RSS lisible.")
    return articles

# ============================================================
# PARTIS POLITIQUES
# Les présentations sont descriptives et renvoient aux sources
# officielles des partis pour les programmes à jour.
# ============================================================
PARTIS = {
    "Rassemblement national": {
        "presentation": "Le site officiel publie les communiqués du mouvement, ses propositions, ses activités parlementaires et les informations sur son organisation.",
        "reperes": "Consulter les rubriques « Nos idées », les communiqués et les propositions directement sur le site officiel.",
        "site": "https://www.rassemblementnational.fr/",
        "source": "Site officiel du Rassemblement national"
    },
    "Renaissance": {
        "presentation": "Renaissance présente notamment ses propositions sur l'économie, l'écologie, la nation, le travail, l'égalité des chances et les institutions.",
        "reperes": "Le parti met en avant le travail, l'innovation, l'écologie, la décentralisation et la fermeté républicaine dans ses textes de présentation.",
        "site": "https://parti-renaissance.fr/",
        "source": "Site officiel de Renaissance"
    },
    "La France insoumise": {
        "presentation": "La France insoumise publie son programme, ses propositions, ses communiqués et ses actualités politiques.",
        "reperes": "Le programme « L'Avenir en commun » présente notamment des propositions sur les salaires, les retraites, les prix, la fiscalité et l'écologie.",
        "site": "https://lafranceinsoumise.fr/",
        "source": "Site officiel de La France insoumise"
    },
    "Parti socialiste": {
        "presentation": "Le Parti socialiste se présente comme une formation attachée au progrès humain, à la justice sociale, à la démocratie et à la solidarité.",
        "reperes": "Ses textes officiels abordent notamment la redistribution des richesses, les droits sociaux, l'écologie et les services publics.",
        "site": "https://parti-socialiste.fr/",
        "source": "Site officiel du Parti socialiste"
    },
    "Les Républicains": {
        "presentation": "Les Républicains se présentent comme une formation politique de droite. Leur site publie leurs propositions, leurs prises de position et les informations sur leur organisation.",
        "reperes": "Les thèmes abordés sur le site comprennent notamment l'éducation, le pouvoir d'achat, les retraites, l'économie et les questions régaliennes.",
        "site": "https://republicains.fr/",
        "source": "Site officiel des Républicains"
    },
    "Les Écologistes": {
        "presentation": "Les Écologistes placent les enjeux écologiques au centre de leur projet politique et publient leurs propositions, communiqués et campagnes.",
        "reperes": "Leurs publications abordent notamment la transition écologique, la justice sociale, la santé environnementale et la protection du vivant.",
        "site": "https://www.lesecologistes.fr/",
        "source": "Site officiel des Écologistes"
    },
    "Parti communiste français": {
        "presentation": "Fondé en 1920, le Parti communiste français présente son projet comme visant l'autonomie et l'épanouissement de chacun et la lutte contre les formes d'exploitation et de domination.",
        "reperes": "Le PCF publie des propositions thématiques, ses textes de congrès et des informations sur ses élus et son organisation locale.",
        "site": "https://www.pcf.fr/",
        "source": "Site officiel du Parti communiste français"
    },
    "Autres partis": {
        "presentation": "Cette rubrique permet de consulter d'autres formations politiques françaises qui ne figurent pas dans la liste principale.",
        "reperes": "Pour identifier les groupes représentés à l'Assemblée nationale, consulter le site officiel de l'Assemblée.",
        "site": "https://www.assemblee-nationale.fr/dyn/17/organes",
        "source": "Assemblée nationale – groupes et organes"
    }
}

# ============================================================
# MODELES CSV
# ============================================================
MODELE_SONDAGES = pd.DataFrame(columns=[
    "institut", "date", "question", "parti", "pourcentage", "source"
])

MODELE_ELECTIONS = pd.DataFrame(columns=[
    "election", "annee", "tour", "territoire",
    "candidat_ou_liste", "parti", "voix", "pourcentage", "source"
])

def lire_csv(fichier):
    """Lit un CSV en essayant plusieurs encodages courants."""
    try:
        return pd.read_csv(fichier)
    except UnicodeDecodeError:
        fichier.seek(0)
        return pd.read_csv(fichier, encoding="latin-1")

# ============================================================
# TITRE ET NAVIGATION
# ============================================================
st.title("🗳️ Tout_Politique")
st.subheader("Toute la politique française au même endroit")
st.write("Actualités, sondages, élections, partis politiques et statistiques.")

menu = st.sidebar.radio(
    "NAVIGATION",
    [
        "Accueil",
        "Actualités",
        "Sondages",
        "Partis politiques",
        "Élections",
        "Institutions",
        "Revenus"
    ]
)

# ============================================================
# ACCUEIL
# ============================================================
if menu == "Accueil":
    st.header("Bienvenue sur Tout_Politique")
    col1, col2, col3 = st.columns(3)
    col1.metric("Rubriques", "7")
    col2.metric("Flux d'actualités", str(len(FLUX)))
    col3.metric("Mise en cache des actualités", "15 min")

    st.info(
        "Une plateforme d'information pour consulter des sources, "
        "comprendre les institutions et suivre la vie politique française."
    )
    st.subheader("Les grandes rubriques")
    st.write("📰 Actualités politiques")
    st.write("📊 Sondages et intentions de vote")
    st.write("🏛️ Présentation des partis politiques")
    st.write("🗳️ Résultats électoraux officiels")
    st.write("🏛️ Institutions françaises")
    st.write("💶 Simulateur de revenus publicitaires")

    st.caption(
        "Les sondages sont des mesures d'opinion à une date donnée : "
        "ils ne constituent pas des résultats électoraux ni des prédictions."
    )

# ============================================================
# ACTUALITES
# ============================================================
elif menu == "Actualités":
    st.header("📰 Actualités politiques")
    if st.button("Actualiser les actualités"):
        st.cache_data.clear()
        st.rerun()

    for nom, url in FLUX.items():
        with st.expander(nom, expanded=(nom == "Vie publique – Actualités")):
            try:
                actualites = recuperer_actualites(url)
                if not actualites:
                    st.info(
                        "Aucun article reçu pour le moment. "
                        "Le flux peut être temporairement indisponible."
                    )
                for article in actualites:
                    st.markdown(f"### {article['Titre']}")
                    st.caption(article["Date"])
                    if article["Résumé"]:
                        st.write(article["Résumé"], unsafe_allow_html=False)
                    if article["Lien"].startswith("http"):
                        st.markdown(f"[Lire l'article original]({article['Lien']})")
                    st.divider()
            except Exception as erreur:
                st.warning(f"Flux momentanément indisponible : {erreur}")

# ============================================================
# SONDAGES
# ============================================================
elif menu == "Sondages":
    st.header("📊 Sondages politiques")
    st.write(
        "Importe un fichier CSV contenant des sondages publiés. "
        "Chaque chiffre doit être accompagné de sa date et de sa source."
    )

    with st.expander("Format du fichier CSV attendu"):
        st.code("institut,date,question,parti,pourcentage,source")
        st.download_button(
            "Télécharger un modèle CSV pour les sondages",
            MODELE_SONDAGES.to_csv(index=False).encode("utf-8-sig"),
            file_name="modele_sondages.csv",
            mime="text/csv"
        )

    fichier = st.file_uploader(
        "Importer les sondages (CSV)",
        type=["csv"],
        key="sondages_csv"
    )

    if fichier is not None:
        try:
            donnees = lire_csv(fichier)
            colonnes_requises = {
                "institut", "date", "question", "parti", "pourcentage", "source"
            }
            manquantes = colonnes_requises - set(donnees.columns)

            if manquantes:
                st.error("Colonnes manquantes : " + ", ".join(sorted(manquantes)))
                st.info("Télécharge le modèle CSV ci-dessus pour respecter le format.")
            else:
                donnees["pourcentage"] = pd.to_numeric(
                    donnees["pourcentage"], errors="coerce"
                )
                donnees["date"] = pd.to_datetime(
                    donnees["date"], errors="coerce"
                )
                donnees = donnees.dropna(subset=["pourcentage", "date", "parti"])

                if donnees.empty:
                    st.warning("Le fichier ne contient aucune ligne exploitable.")
                else:
                    st.subheader("Données importées")
                    st.dataframe(donnees, use_container_width=True)

                    questions = sorted(donnees["question"].dropna().unique())
                    question_choisie = st.selectbox(
                        "Choisir une question de sondage",
                        questions
                    )
                    selection = donnees[donnees["question"] == question_choisie]

                    st.subheader("Comparaison des résultats publiés")
                    graphique = selection.groupby("parti")["pourcentage"].mean()
                    st.bar_chart(graphique)

                    st.caption(
                        "Le graphique reprend les données du fichier importé. "
                        "Si plusieurs sondages portent sur la même question, "
                        "la moyenne affichée est une moyenne simple et non un "
                        "agrégat statistique pondéré."
                    )

                    st.subheader("Sources des sondages")
                    for _, ligne in selection.iterrows():
                        st.write(
                            f"**{ligne['institut']}** — "
                            f"{ligne['date'].strftime('%d/%m/%Y')} — "
                            f"{ligne['parti']} : {ligne['pourcentage']} %"
                        )
                        lien = str(ligne["source"])
                        if lien.startswith("http"):
                            st.markdown(f"[Consulter la publication]({lien})")
        except Exception as erreur:
            st.error(f"Impossible de lire ce fichier CSV : {erreur}")
    else:
        st.info(
            "Aucun sondage importé. Les chiffres ne sont pas inventés : "
            "importe un fichier contenant des résultats publiés et sourcés."
        )

    st.markdown("**Quelques instituts à consulter :**")
    st.markdown(
        "- [IFOP](https://www.ifop.com/)\n"
        "- [Ipsos](https://www.ipsos.com/fr-fr)\n"
        "- [Harris Interactive](https://harris-interactive.fr/)\n"
        "- [OpinionWay](https://www.opinion-way.com/)\n"
        "- [Elabe](https://elabe.fr/)"
    )
    st.caption(
        "Toujours vérifier la date, la taille et la composition de l'échantillon, "
        "la méthode et le commanditaire du sondage sur sa publication originale."
    )

# ============================================================
# PARTIS POLITIQUES
# ============================================================
elif menu == "Partis politiques":
    st.header("🏛️ Les partis politiques")
    st.write(
        "Fiches de présentation et liens vers les sites officiels. "
        "Les programmes et responsables peuvent évoluer : consulte les sources "
        "officielles pour les informations les plus récentes."
    )

    recherche = st.text_input("Rechercher un parti")
    partis_a_afficher = [
        nom for nom in PARTIS
        if recherche.lower() in nom.lower()
    ]

    if not partis_a_afficher:
        st.info("Aucun parti ne correspond à cette recherche.")

    for parti in partis_a_afficher:
        infos = PARTIS[parti]
        with st.expander(parti):
            st.write("**Présentation**")
            st.write(infos["presentation"])
            st.write("**Repères et thèmes publiés**")
            st.write(infos["reperes"])
            st.markdown(f"🌐 [Site officiel : {parti}]({infos['site']})")
            st.caption(f"Source : {infos['source']}")

    st.info(
        "Les présentations résument des informations publiées par les partis "
        "eux-mêmes. Elles ne constituent ni un classement ni une recommandation. "
        "Pour comparer leurs propositions, consulte les programmes complets."
    )

# ============================================================
# ELECTIONS
# ============================================================
elif menu == "Élections":
    st.header("🗳️ Résultats électoraux")
    st.write(
        "Importe des résultats officiels pour afficher les voix et les pourcentages."
    )

    st.markdown(
        "Sources officielles : "
        "[Ministère de l'Intérieur – résultats]("
        "https://www.elections.interieur.gouv.fr/resultats) · "
        "[Archives des résultats]("
        "https://www.archives-resultats-elections.interieur.gouv.fr/)"
    )

    with st.expander("Format du fichier CSV attendu"):
        st.code(
            "election,annee,tour,territoire,candidat_ou_liste,"
            "parti,voix,pourcentage,source"
        )
        st.download_button(
            "Télécharger un modèle CSV pour les élections",
            MODELE_ELECTIONS.to_csv(index=False).encode("utf-8-sig"),
            file_name="modele_elections.csv",
            mime="text/csv"
        )

    fichier = st.file_uploader(
        "Importer les résultats (CSV)",
        type=["csv"],
        key="elections_csv"
    )

    if fichier is not None:
        try:
            resultats = lire_csv(fichier)
            colonnes_requises = {
                "election", "annee", "tour", "territoire",
                "candidat_ou_liste", "parti", "voix", "pourcentage", "source"
            }
            manquantes = colonnes_requises - set(resultats.columns)

            if manquantes:
                st.error("Colonnes manquantes : " + ", ".join(sorted(manquantes)))
                st.info("Télécharge le modèle CSV ci-dessus pour respecter le format.")
            else:
                resultats["pourcentage"] = pd.to_numeric(
                    resultats["pourcentage"], errors="coerce"
                )
                resultats["voix"] = pd.to_numeric(
                    resultats["voix"], errors="coerce"
                )
                resultats["annee"] = pd.to_numeric(
                    resultats["annee"], errors="coerce"
                )

                resultats = resultats.dropna(
                    subset=["pourcentage", "candidat_ou_liste", "annee"]
                )

                if resultats.empty:
                    st.warning("Le fichier ne contient aucune ligne exploitable.")
                else:
                    st.subheader("Résultats importés")
                    types_elections = sorted(resultats["election"].dropna().unique())
                    type_choisi = st.selectbox(
                        "Type d'élection", types_elections
                    )
                    filtrer = resultats[resultats["election"] == type_choisi]

                    annees = sorted(
                        filtrer["annee"].dropna().astype(int).unique().tolist(),
                        reverse=True
                    )
                    annee_choisie = st.selectbox("Année", annees)
                    filtrer = filtrer[filtrer["annee"] == annee_choisie]

                    tours = sorted(filtrer["tour"].dropna().unique())
                    if tours:
                        tour_choisi = st.selectbox("Tour", tours)
                        filtrer = filtrer[filtrer["tour"] == tour_choisi]

                    territoires = sorted(filtrer["territoire"].dropna().unique())
                    if territoires:
                        territoire_choisi = st.selectbox(
                            "Territoire", territoires
                        )
                        filtrer = filtrer[
                            filtrer["territoire"] == territoire_choisi
                        ]

                    st.dataframe(filtrer, use_container_width=True)

                    st.subheader("Graphique des résultats")
                    graphique = filtrer.set_index(
                        "candidat_ou_liste"
                    )["pourcentage"]
                    st.bar_chart(graphique)

                    st.subheader("Sources")
                    for lien in filtrer["source"].dropna().astype(str).unique():
                        if lien.startswith("http"):
                            st.markdown(f"[Consulter la source officielle]({lien})")
        except Exception as erreur:
            st.error(f"Impossible de lire ce fichier CSV : {erreur}")
    else:
        st.info(
            "Aucun résultat importé. Tu peux télécharger le modèle CSV puis "
            "le remplir avec les données officielles."
        )

# ============================================================
# INSTITUTIONS
# ============================================================
elif menu == "Institutions":
    st.header("🏛️ Institutions françaises")
    institutions = {
        "Présidence de la République": "https://www.elysee.fr/",
        "Assemblée nationale": "https://www.assemblee-nationale.fr/",
        "Sénat": "https://www.senat.fr/",
        "Gouvernement": "https://www.info.gouv.fr/",
        "Conseil constitutionnel": "https://www.conseil-constitutionnel.fr/",
        "Conseil d'État": "https://www.conseil-etat.fr/",
        "Vie publique": "https://www.vie-publique.fr/",
        "Ministère de l'Intérieur – élections": "https://www.elections.interieur.gouv.fr/"
    }
    for nom, lien in institutions.items():
        st.markdown(f"### [{nom}]({lien})")

# ============================================================
# REVENUS
# ============================================================
elif menu == "Revenus":
    st.header("💶 Estimation des revenus publicitaires")
    st.write(
        "Simule les revenus publicitaires éventuels de ton site. "
        "Il s'agit d'une estimation et non d'un revenu garanti."
    )

    visites = st.number_input(
        "Nombre de visites mensuelles", min_value=0, value=1000, step=100
    )
    pages = st.number_input(
        "Pages vues par visite", min_value=1, value=2, step=1
    )
    rpm = st.number_input(
        "Revenu hypothétique pour 1 000 pages publicitaires (€)",
        min_value=0.0, value=1.0, step=0.1
    )
    taux = st.slider(
        "Pourcentage des pages avec publicité", 0, 100, 70
    )

    pages_publicitaires = visites * pages * taux / 100
    revenus = (pages_publicitaires / 1000) * rpm

    st.metric("Revenu mensuel théorique", f"{revenus:.2f} €")
    st.caption(
        "Le résultat dépend notamment de la régie publicitaire, du pays des visiteurs, "
        "du format des annonces et des conditions de diffusion."
    )

# ============================================================
# PIED DE PAGE
# ============================================================
st.divider()
st.caption(
    f"Tout_Politique © {datetime.now().year} | "
    "Plateforme indépendante d'information politique."
)
st.caption(
    "Les sondages, résultats et actualités doivent être vérifiés auprès de leurs sources. "
    "Les données importées restent sous la responsabilité de la personne qui les ajoute."
)
