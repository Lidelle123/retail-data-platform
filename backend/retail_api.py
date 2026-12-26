from flask import Flask, jsonify, request, render_template

from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError

app = Flask(__name__)

engine = create_engine(
    "postgresql+psycopg2://admin:admin123"
    "@localhost:5432/retail_dw",
    pool_pre_ping=True
)

def query(sql, params=None):

    with engine.connect() as conn:

        resultat = conn.execute(
            text(sql),
            params or {}
        )

        return [
            dict(r)
            for r in resultat.mappings()
        ]
        
        
@app.get("/")
def accueil():
    return jsonify({
        "application": "Retail Analytics API"
    })
    
@app.get("/api/kpi")
def kpi():

    sql = """
        SELECT
            chiffre_affaires AS ca_total,
            cout_total,
            marge_totale,
            nombre_commandes AS nb_commandes,
            nombre_clients AS nb_clients,
            quantite_vendue,
            panier_moyen
        FROM serving.kpi_global
    """

    resultat = query(sql)

    return jsonify(resultat[0])

@app.get("/api/ventes/regions")
def regions():

    region = request.args.get("region")

    sql = """
        SELECT
            region,
            chiffre_affaires AS ca_total,
            marge AS marge_totale,
            quantite_vendue,
            nombre_commandes AS nb_commandes
        FROM serving.ventes_par_region
    """

    params = {}

    if region:

        sql += " WHERE region = :region"

        params["region"] = region

    sql += " ORDER BY ca_total DESC"

    return jsonify(query(sql, params))

@app.get("/api/ventes/categories")
def categories():

    categorie = request.args.get("categorie")

    sql = """
        SELECT
            categorie,
            chiffre_affaires AS ca_total,
            marge AS marge_totale,
            quantite_vendue,
            taux_marge_pct
        FROM serving.ventes_par_categorie
    """

    params = {}

    if categorie:

        sql += " WHERE categorie = :categorie"

        params["categorie"] = categorie

    sql += " ORDER BY ca_total DESC"

    return jsonify(query(sql, params))

@app.get("/api/produits/top")
def top():

    valeur = request.args.get("limit", "10")

    try:
        limit = int(valeur)

    except ValueError:
        return jsonify({
            "error": "limit doit etre un entier"
        }), 400

    if not 1 <= limit <= 10:
        return jsonify({
            "error": "limit doit etre compris entre 1 et 10"
        }), 400

    sql = """
        SELECT
            produit_id,
            nom,
            categorie,
            marque,
            quantite_vendue,
            chiffre_affaires AS ca_total,
            marge AS marge_totale
        FROM serving.top_produits
        ORDER BY quantite_vendue DESC, produit_id
        LIMIT :limit
    """

    return jsonify(
        query(sql, {"limit": limit})
    )
    
    
@app.get("/api/magasins/performance")
def magasins():

    ville = request.args.get("ville")
    region = request.args.get("region")

    sql = """
        SELECT
            rang,
            magasin_id,
            nom,
            ville,
            region,
            chiffre_affaires AS ca_total,
            marge AS marge_totale,
            taux_marge_pct,
            nombre_commandes AS nb_commandes,
            panier_moyen
        FROM serving.performance_magasins
    """

    conditions = []

    params = {}

    if ville:

        conditions.append("ville = :ville")

        params["ville"] = ville

    if region:

        conditions.append("region = :region")

        params["region"] = region

    if conditions:

        sql += " WHERE " + " AND ".join(conditions)

    sql += " ORDER BY ca_total DESC"

    return jsonify(query(sql, params))

@app.get("/api/health")
def health():

    try:

        query("SELECT 1")

        return jsonify({
            "status": "OK"
        })

    except SQLAlchemyError:

        return jsonify({
            "status": "ERROR"
        }), 503
        
@app.errorhandler(SQLAlchemyError)
def erreur_base(exception):

    app.logger.error(str(exception))

    return jsonify({
        "error": "Erreur lors de l'acces aux donnees"
    }), 500
    

@app.get("/dashboard")
def dashboard():

    return render_template("dashboard.html")
    
    
if __name__ == "__main__":
    app.run(port=5000)