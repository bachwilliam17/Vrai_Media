import os, requests, json, shutil
from dotenv import load_dotenv
from datetime import date

load_dotenv()
TOKEN_FILE = "tokens.json"

# Authentification compte X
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
    payload = {"text": text} if text else {}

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



# ------------------------------------------------------------------
# PUBLICATION QUOTIDIENNE
# Publie un à un tous les posts quotidiens, puis range
# chaque post publié dans Archives/<date du jour>/.
# ------------------------------------------------------------------
def daily_posts():
    extensions = (".png", ".jpg", ".jpeg", ".webp", ".gif")

    # Liste des images à poster dans le dossier
    post_images = sorted(
        f for f in os.listdir(".")
        if os.path.isfile(f) and f.lower().endswith(extensions)
    )

    if not post_images:
        print("Aucune image à publier.")
        return

    # Créer le dossier utilisé pour archiver les posts si pas déjà fait
    archives_dir = os.path.join("Archives", date.today().isoformat())
    os.makedirs(archives_dir, exist_ok=True)

    # Publier les posts
    for post_image in post_images:
        try:
            # Publication d'un post
            post("Test", [post_image])
        except requests.HTTPError as e:
            print(f"Échec pour {post_image}: {e.response.text}")
            continue

        # Archiver le post automatiquement
        shutil.move(post_image, os.path.join(archives_dir, post_image))
        print(f"Post {post_image} archivé dans le dossier {archives_dir}")

    

# ------------------------------------------------------------------
# POINT D'ENTRÉE DU SCRIPT
# Ce bloc ne s'exécute que si on lance le fichier directement
# (python post_x.py ...), pas si on l'importe depuis un autre script.
# ------------------------------------------------------------------
if __name__ == "__main__":
    daily_posts()