from flask import Flask, jsonify, request
import math

app = Flask(__name__)

produits = [
    {"id": 1, "nom": "Ordinateur", "prix": 800},
    {"id": 2, "nom": "Smartphone", "prix": 500}
]

magasins = [
    {
        "id": 1,
        "nom": "Retail Paris",
        "ville": "Paris"
    },
    {
        "id": 2,
        "nom": "Retail Lyon",
        "ville": "Lyon"
    }
]

def produit_valide(data):

    if not isinstance(data, dict):
        return False

    nom = data.get("nom")
    prix = data.get("prix")

    return (
        isinstance(nom, str)
        and bool(nom.strip())
        and type(prix) in (int, float)
        and 0 < prix <= 1_000_000_000
        and math.isfinite(prix)
    )

def magasin_valide(data):

    return (
        isinstance(data, dict)
        and all(
            isinstance(data.get(cle), str)
            and bool(data[cle].strip())
            for cle in ["nom", "ville"]
        )
    )


@app.get("/")
def accueil():
    return jsonify({"message": "Retail API"})


@app.get("/api/produits")
def liste():
    return jsonify(produits)


@app.get("/api/produits/<int:id>")
def detail(id):

    p = next(
        (p for p in produits if p["id"] == id),
        None
    )

    if p is None:
        return jsonify({
            "error": "Produit introuvable"
        }), 404

    return jsonify(p)


@app.post("/api/produits")
def ajouter():

    data = request.get_json(silent=True)

    if not produit_valide(data):
        return jsonify({
            "error": "Nom valide et prix positif obligatoires"
        }), 400

    p = {
        "id": max(
            (p["id"] for p in produits),
            default=0
        ) + 1,
        "nom": data["nom"],
        "prix": data["prix"]
    }

    produits.append(p)

    return jsonify(p), 201


@app.put("/api/produits/<int:id>")
def modifier(id):

    data = request.get_json(silent=True)

    if not produit_valide(data):
        return jsonify({
            "error": "Nom valide et prix positif obligatoires"
        }), 400

    for p in produits:

        if p["id"] == id:

            p.update(
                nom=data["nom"],
                prix=data["prix"]
            )

            return jsonify(p)

    return jsonify({
        "error": "Produit introuvable"
    }), 404
    
    
@app.delete("/api/produits/<int:id>")
def supprimer(id):

    for p in produits:

        if p["id"] == id:

            produits.remove(p)

            return "", 204

    return jsonify({
        "error": "Produit introuvable"
    }), 404
    
    
@app.get("/api/magasins")
def liste_magasins():

    return jsonify(magasins)


@app.get("/api/magasins/<int:id>")
def detail_magasin(id):

    magasin = next(
        (m for m in magasins if m["id"] == id),
        None
    )

    if magasin is None:
        return jsonify({
            "error": "Magasin introuvable"
        }), 404

    return jsonify(magasin)


@app.post("/api/magasins")
def ajouter_magasin():

    data = request.get_json(silent=True)

    if not magasin_valide(data):
        return jsonify({
            "error": "Nom et ville obligatoires"
        }), 400

    magasin = {
        "id": max(
            (m["id"] for m in magasins),
            default=0
        ) + 1,
        "nom": data["nom"],
        "ville": data["ville"]
    }

    magasins.append(magasin)

    return jsonify(magasin), 201


@app.put("/api/magasins/<int:id>")
def modifier_magasin(id):

    data = request.get_json(silent=True)

    if not magasin_valide(data):
        return jsonify({
            "error": "Nom et ville obligatoires"
        }), 400

    for magasin in magasins:

        if magasin["id"] == id:

            magasin.update(
                nom=data["nom"],
                ville=data["ville"]
            )

            return jsonify(magasin), 200

    return jsonify({
        "error": "Magasin introuvable"
    }), 404


@app.delete("/api/magasins/<int:id>")
def supprimer_magasin(id):

    for magasin in magasins:

        if magasin["id"] == id:

            magasins.remove(magasin)

            return "", 204

    return jsonify({
        "error": "Magasin introuvable"
    }), 404
    
    
if __name__ == "__main__":
    app.run(port=5000)