import os, sys, requests
from requests_oauthlib import OAuth1

auth = OAuth1(
    os.environ[]
)

# ------------------------------------------------------------------
# 2. UPLOAD D'UNE IMAGE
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