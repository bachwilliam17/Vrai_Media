import sys
sys.path.insert(0, 'C:\\Users\\Admin\\Documents\\Python_Library\\LLM-Requests-via-Python')
from IA_prompts import prompt_IA
from get_articles import get_articles, get_description_articles, get_articles_string
from get_points_de_vue import get_points_de_vue

import json

# Recuperer tous les articles
medias_data_json = "flux_rss_medias.json"
articles = get_articles(medias_data_json)

# Enregistrer les articles dans un fichier
with open("outputs/description_articles.txt", 'w',  encoding="utf-8") as f:
    for articles_dict in articles['medias']:
        f.write(f"\n\n\n{articles_dict['journal']}")
        f.write(f"\n{articles_dict['orientation']}")
        for article in articles_dict['articles']:
            f.write(f"\n\nArticle numero {article['id']}")
            f.write(f"\n{article['titre']}")
            f.write(
                f"\nDescription: {article['description']}"
                .encode("utf-8", errors="replace")
                .decode("utf-8")
            )

# Recuperer la version textuelle des articles pour le prompt IA
articles_string = get_articles_string(articles)
with open("outputs/titres_articles.txt", 'w', encoding="utf-8") as f:
    f.write(
        articles_string
        .encode("utf-8", errors="replace")
        .decode("utf-8")
    )

# Recuperer la liste des sujets majeurs avec l'IA
with open('prompts/prompt_sujets.txt', 'r') as f:
    prompt_sujets = f.read()
sujets = prompt_IA("gpt-5.4-mini", prompt_sujets, articles_string)
sujets_dict = json.loads(sujets)
print("\nSujets majeurs recuperes.")

# Recuperer la synthese des points de vue pour chaque camp avec l'IA
articles_descriptions = get_description_articles(articles)
with open('prompts/prompt_synthese.txt', 'r') as f:
    prompt_synthese = f.read()
pdv = get_points_de_vue(sujets_dict, articles_descriptions, prompt_synthese)

with open("outputs/synthese_sujets.txt", 'w', encoding="utf-8") as f:
    for sujet in sujets_dict['sujets']:
        nom_sujet = sujet['nom_sujet']

        if nom_sujet in pdv:
            f.write(
                f"\n\nSUJET: {nom_sujet}".upper()
                .encode("utf-8", errors="replace")
                .decode("utf-8")
            )
            f.write(
                f"\n{pdv[nom_sujet]}"
                .encode("utf-8", errors="replace")
                .decode("utf-8")
            )

print("\nExecution terminee.")