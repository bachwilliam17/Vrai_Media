import os, sys, requests, json
from dotenv import load_dotenv

load_dotenv()
TOKEN_FILE = "tokens.json"

def get_access_token():
    # Refresh token de départ
    refresh = os.environ["X_REFRESH_TOKEN"]
    # S'il existe une version plus récente, sauvegardée lors d'un lancement précédent, on la prend
    if os.path.exists(TOKEN_FILE):
        refresh = json.load(open(TOKEN_FILE))["refresh_token"]
    # Demande à X un nouvel access token, l'app s'identifiant avec son Client ID et son Client Secret
    r = requests.post(
        "https://api.x.com/2/oauth2/token",
        auth=(os.environ["X_CLIENT_ID"], os.environ["X_CLIENT_SECRET"]),
        data={"grant_type": "refresh_token", "refresh_token": refresh},
    )
    r.raise_for_status()
    # Récupère les jetons renvoyés : access token et nouveau refresh token
    tokens = r.json()
    # Sauvegarde le nouveau refresh token pour le prochain lancement
    json.dump({"refresh_token": tokens["refresh_token"]}, open(TOKEN_FILE, "w"))
    # Renvoie l'access token, qui servira à uploader les images et à publier
    return tokens["access_token"]

# ------------------------------------------------------------------
# UPLOAD D'UNE IMAGE
# Sur X, on ne joint pas directement une image à un post : on l'envoie
# d'abord sur les serveurs de X, qui renvoient un identifiant de média.
# C'est cet identifiant qu'on rattache ensuite au post.
# ------------------------------------------------------------------
def upload_image(path, headers):

    with open(path, "rb") as f:

        # Envoyer l'image à X
        r = requests.post(
            "https://api.x.com/2/media/upload",
            headers=headers,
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
    headers = {"Authorization": f"Bearer {get_access_token()}"}
    # Contenu du post à commencer par le texte
    payload = {"text": text}

    # Ajoute la ou les image(s) au post
    if image_paths:
        ids = [upload_image(p, headers) for p in image_paths]
        payload["media"] = {"media_ids": ids}

    # Envoyer la requête de création de post à l'API X
    r = requests.post(
        "https://api.x.com/2/tweets", 
        headers=headers, 
        json=payload
    )
    r.raise_for_status()

    # Retrouver l'URL du post
    post_id = r.json()["data"]["id"]
    print(f"Post publié: https://x.com/i/status/{post_id}")

    return post_id


def daily_posts():
    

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