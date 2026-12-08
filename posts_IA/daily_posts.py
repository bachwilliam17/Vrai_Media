import os, sys, requests
from requests_oauthlib import OAuth1

auth = OAuth1(
    os.environ["X_API_KEY"]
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


# ------------------------------------------------------------------
# POINT D'ENTRÉE DU SCRIPT
# Ce bloc ne s'exécute que si on lance le fichier directement
# (python post_x.py ...), pas si on l'importe depuis un autre script.
# ------------------------------------------------------------------
if __name__ == "__main__":
    # Usage : python post_x.py sujet_1.txt image1.png [image2.png ...]
    #   sys.argv[0] = "post_x.py" (le nom du script)
    #   sys.argv[1] = le fichier texte contenant le post
    #   sys.argv[2:] = toutes les images éventuelles qui suivent
    text = open(sys.argv[1], encoding="utf-8").read().strip()

    # Publier le post
    post(text, sys.argv[2:])