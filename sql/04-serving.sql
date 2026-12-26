

CREATE VIEW serving.kpi_global AS
SELECT SUM(chiffre_affaires)       AS chiffre_affaires,
       SUM(cout_total)             AS cout_total,
       SUM(marge)                  AS marge_totale,
       COUNT(DISTINCT commande_id) AS nombre_commandes,
       COUNT(DISTINCT client_key)  AS nombre_clients,
       SUM(quantite)               AS quantite_vendue,
       ROUND(SUM(chiffre_affaires)
             / NULLIF(COUNT(DISTINCT commande_id), 0), 2) AS panier_moyen
FROM warehouse.fact_ventes;


CREATE VIEW serving.ventes_mensuelles AS
SELECT d.annee, d.mois,
       SUM(f.chiffre_affaires) AS chiffre_affaires,
       SUM(f.marge)            AS marge
FROM warehouse.fact_ventes f
JOIN warehouse.dim_date d ON f.date_key = d.date_key
GROUP BY d.annee, d.mois;


CREATE VIEW serving.ventes_par_region AS
SELECT m.region,
       SUM(f.chiffre_affaires)       AS chiffre_affaires,
       SUM(f.marge)                  AS marge,
       SUM(f.quantite)               AS quantite_vendue,
       COUNT(DISTINCT f.commande_id) AS nombre_commandes
FROM warehouse.fact_ventes f
JOIN warehouse.dim_magasin m ON f.magasin_key = m.magasin_key
GROUP BY m.region;


CREATE VIEW serving.ventes_par_categorie AS
SELECT p.categorie,
       SUM(f.chiffre_affaires) AS chiffre_affaires,
       SUM(f.marge)            AS marge,
       SUM(f.quantite)         AS quantite_vendue,
       ROUND(100 * SUM(f.marge)
             / NULLIF(SUM(f.chiffre_affaires), 0), 2) AS taux_marge_pct
FROM warehouse.fact_ventes f
JOIN warehouse.dim_produit p ON f.produit_key = p.produit_key
GROUP BY p.categorie;


CREATE VIEW serving.top_produits AS
SELECT p.produit_id, p.nom, p.categorie, p.marque,
       SUM(f.quantite)         AS quantite_vendue,
       SUM(f.chiffre_affaires) AS chiffre_affaires,
       SUM(f.marge)            AS marge
FROM warehouse.fact_ventes f
JOIN warehouse.dim_produit p ON f.produit_key = p.produit_key
GROUP BY p.produit_key, p.produit_id, p.nom, p.categorie, p.marque
ORDER BY quantite_vendue DESC, p.produit_id
LIMIT 10;


CREATE VIEW serving.performance_magasins AS
SELECT RANK() OVER (ORDER BY SUM(f.chiffre_affaires) DESC) AS rang,
       m.magasin_id, m.nom, m.ville, m.region,
       SUM(f.chiffre_affaires)       AS chiffre_affaires,
       SUM(f.marge)                  AS marge,
       ROUND(100 * SUM(f.marge)
             / NULLIF(SUM(f.chiffre_affaires), 0), 2) AS taux_marge_pct,
       COUNT(DISTINCT f.commande_id) AS nombre_commandes,
       ROUND(SUM(f.chiffre_affaires)
             / NULLIF(COUNT(DISTINCT f.commande_id), 0), 2) AS panier_moyen
FROM warehouse.fact_ventes f
JOIN warehouse.dim_magasin m ON f.magasin_key = m.magasin_key
GROUP BY m.magasin_key, m.magasin_id, m.nom, m.ville, m.region;


SELECT * FROM serving.kpi_global;
SELECT * FROM serving.ventes_mensuelles ORDER BY annee, mois;
SELECT * FROM serving.ventes_par_region ORDER BY chiffre_affaires DESC;
SELECT * FROM serving.ventes_par_categorie ORDER BY chiffre_affaires DESC;
SELECT * FROM serving.top_produits ORDER BY quantite_vendue DESC, produit_id;
SELECT * FROM serving.performance_magasins ORDER BY rang;
