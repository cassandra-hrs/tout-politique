
import streamlit as st
import pandas as pd
import feedparser
import requests

# =================================
# CONFIGURATION
# =================================

st.set_page_config(
    page_title="Tout_Politique",
    page_icon="🗳️",
    layout="wide"
)

# =================================
# DESIGN
# =================================

st.markdown("""
<style>
.stApp {
    background-color: #f3f5f9;
}
h1 {
    color: #17365d;
}
h2, h3 {
    color: #234d70;
}
</style>
""", unsafe_allow_html=True)

# =================================
# TITRE
# =================================

st.title("🗳️ Tout_Politique")

st.subheader(
    "Toute la politique française au même endroit"
)

st.write(
    "Actualités, sondages, élections, "
    "partis politiques et statistiques."
)

# =================================
# SOURCES AUTOMATIQUES
# =================================

FLUX = {
    "Actualités": "https://www.vie-publique.fr/actualites-feeds.xml",
    "Lois": "https://www.vie-publique.fr/lois-feeds.xml",
    "Discours": "https://www.vie-publique.fr/discours-feeds.xml",
    "Rapports": "https://www.vie-publique.fr/rapports-feeds.xml",
    "Le Parisien Politique": "https://www.leparisien.fr/politique/rss.xml",
    "Le Figaro A la une": "https://www.lefigaro.fr/rss/figaro_une.xml",
    "Le Monde A la une": "https://www.lemonde.fr/rss/une.xml",
}

@st.cache_data(ttl=900)
def recuperer_actualites(url):
    flux = feedparser.parse(url)
    actualites = []

    for article in flux.entries[:30]:
        actualites.append({
            "Titre": article.get("title", "Sans titre"),
            "Lien": article.get("link", ""),
            "Date": article.get(
                "published",
                "Date inconnue"
            ),
            "Résumé": article.get("summary", "")
        })

    return actualites

# =================================
# MENU
# =================================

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

# =================================
# ACCUEIL
# =================================

if menu == "Accueil":

    st.header("Bienvenue sur Tout_Politique")

    col1, col2, col3 = st.columns(3)

    col1.metric("Rubriques", "7")
    col2.metric("Sources RSS", "4")
    col3.metric("Actualisation", "15 min")

    st.info(
        "Retrouvez ici des informations politiques "
        "françaises avec leurs sources."
    )

    st.subheader("Les grandes rubriques")

    st.write("📰 Actualités politiques")
    st.write("📊 Sondages et intentions de vote")
    st.write("🏛️ Partis politiques")
    st.write("🗳️ Résultats électoraux")
    st.write("📈 Statistiques")
    st.write("💶 Estimation des revenus publicitaires")

# =================================
# ACTUALITES
# =================================

elif menu == "Actualités":

    st.header("📰 Actualités politiques")

    if st.button("Actualiser les actualités"):
        st.cache_data.clear()

    for nom, url in FLUX.items():

        st.subheader(nom)

        try:
            actualites = recuperer_actualites(url)

            for article in actualites:

                st.markdown(
                    f"### {article['Titre']}"
                )

                st.write(article["Date"])

                if article["Résumé"]:
                    st.write(
                        article["Résumé"],
                        unsafe_allow_html=False
                    )

                lien = article["Lien"]

                if lien.startswith("https://"):
                    st.markdown(
                        f"[Lire l'article original]({lien})"
                    )

                st.divider()

        except Exception as erreur:
            st.warning(
                f"Flux momentanément indisponible : {erreur}"
            )

# =================================
# SONDAGES
# =================================

elif menu == "Sondages":

    st.header("📊 Sondages politiques")

    st.write(
        "Importe un fichier CSV contenant "
        "des sondages publiés et sourcés."
    )

    fichier = st.file_uploader(
        "Importer les sondages",
        type=["csv"]
    )

    if fichier:

        donnees = pd.read_csv(fichier)

        st.dataframe(
            donnees,
            use_container_width=True
        )

        if {
            "parti",
            "pourcentage"
        }.issubset(donnees.columns):

            donnees["pourcentage"] = pd.to_numeric(
                donnees["pourcentage"],
                errors="coerce"
            )

            st.subheader("Graphique des sondages")

            graphique = donnees.groupby(
                "parti"
            )["pourcentage"].mean()

            st.bar_chart(graphique)

    else:
        st.info(
            "Aucun sondage importé. "
            "Les chiffres ne sont pas inventés."
        )

# =================================
# PARTIS POLITIQUES
# =================================

elif menu == "Partis politiques":

    st.header("🏛️ Les partis politiques")

    partis = [
        "Rassemblement national",
        "Renaissance",
        "La France insoumise",
        "Parti socialiste",
        "Les Républicains",
        "Les Écologistes",
        "Parti communiste français",
        "Autres partis"
    ]

    for parti in partis:

        with st.expander(parti):
            st.write(
                "Présentation du parti, "
                "programme, propositions et sources "
                "à compléter."
            )

# =================================
# ELECTIONS
# =================================

elif menu == "Élections":

    st.header("🗳️ Résultats électoraux")

    st.write(
        "Importe les résultats officiels "
        "pour afficher les pourcentages."
    )

    fichier = st.file_uploader(
        "Importer les résultats CSV",
        type=["csv"],
        key="elections"
    )

    if fichier:

        resultats = pd.read_csv(fichier)

        st.dataframe(
            resultats,
            use_container_width=True
        )

        if {
            "candidat_ou_liste",
            "pourcentage"
        }.issubset(resultats.columns):

            resultats["pourcentage"] = pd.to_numeric(
                resultats["pourcentage"],
                errors="coerce"
            )

            st.bar_chart(
                resultats.set_index(
                    "candidat_ou_liste"
                )["pourcentage"]
            )

    else:
        st.info(
            "En attente de résultats électoraux."
        )

# =================================
# INSTITUTIONS
# =================================

elif menu == "Institutions":

    st.header("🏛️ Institutions françaises")

    institutions = {
        "Assemblée nationale":
        "https://www.assemblee-nationale.fr/",

        "Sénat":
        "https://www.senat.fr/",

        "Gouvernement":
        "https://www.info.gouv.fr/",

        "Vie publique":
        "https://www.vie-publique.fr/",

        "Ministère de l'Intérieur":
        "https://www.interieur.gouv.fr/",

        "Résultats des élections":
        "https://www.elections.interieur.gouv.fr/"
    }

    for nom, lien in institutions.items():

        st.markdown(
            f"### [{nom}]({lien})"
        )

# =================================
# REVENUS
# =================================

elif menu == "Revenus":

    st.header("💶 Estimation des revenus publicitaires")

    st.write(
        "Simule les revenus publicitaires "
        "éventuels de ton site."
    )

    visites = st.number_input(
        "Nombre de visites mensuelles",
        min_value=0,
        value=1000
    )

    pages = st.number_input(
        "Pages vues par visite",
        min_value=1,
        value=2
    )

    rpm = st.number_input(
        "Revenu hypothétique pour 1000 pages publicitaires (€)",
        min_value=0.0,
        value=1.0
    )

    taux = st.slider(
        "Pourcentage des pages avec publicité",
        0,
        100,
        70
    )

    pages_publicitaires = (
        visites * pages * taux / 100
    )

    revenus = (
        pages_publicitaires / 1000
    ) * rpm

    st.metric(
        "Revenu mensuel théorique",
        f"{revenus:.2f} €"
    )

    st.warning(
        "Cette estimation n'est pas un revenu garanti. "
        "Les publicités doivent être activées auprès "
        "d'une régie et respecter ses conditions."
    )

# =================================
# PIED DE PAGE
# =================================

st.divider()

st.caption(
    "Tout_Politique © 2026 | "
    "Plateforme indépendante d'information politique."
)

st.caption(
    "Les sondages, résultats et actualités "
    "doivent être vérifiés auprès de leurs sources."
)
