import os, sys, requests
from requests_oauthlib import OAuth1

auth = OAuth1(
    os.environ[]
)

# ------------------------------------------------------------------
# UPLOAD D'UNE IMAGE
# Sur X, on ne joint pas directement une image à un post : on l'envoie
# d'abord sur les serveurs de X, qui renvoient un identifiant de média.
# C'est cet identifiant qu'on rattache ensuite au post.
# ------------------------------------------------------------------
def upload_image(path):

    with open(path, "rb") as f:

        # Envoyer l'image à X
        r = requests.post(
            "https://api.x.com/2/media/upload",
            auth=auth,
            files={"media": f},
            data={"media_category": "tweet_image"},
        )
        r.raise_for_status()

        # Identifiant du média renvoyé par X
        return r.json()["data"]["id"]



# ------------------------------------------------------------------
# PUBLICATION DU POST
# Prend le texte du post et, en option, une liste de chemins d'images.
# ------------------------------------------------------------------
def post(text, image_paths=()):
    # Contenu du post à commencer par le texte
    payload = {"text": text}

    # Ajoute la ou les image(s) au post
    if image_paths:
        ids = [upload_image(p) for p in image_paths]
        payload["media"] = {"media_ids": ids}

    # Envoyer la requête de création de post à l'API X
    r = requests.post("https://api.x.com/2/tweets", json=payload)
    r.raise_for_status()

    # Retrouver l'URL du post
    post_id = r.json()["data"]["id"]
    print(f"Post publié: https://x.com/i/status/{post_id}")

    return post_id
