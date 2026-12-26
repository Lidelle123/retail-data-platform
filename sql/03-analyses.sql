
SELECT d.annee, SUM(f.chiffre_affaires) AS ca_eur
FROM warehouse.fact_ventes f
JOIN warehouse.dim_date d ON f.date_key = d.date_key
GROUP BY d.annee
ORDER BY d.annee;

SELECT SUM(chiffre_affaires) AS ca_global
FROM warehouse.fact_ventes;

SELECT d.annee, d.mois, SUM(f.chiffre_affaires) AS ca
FROM warehouse.fact_ventes f
JOIN warehouse.dim_date d ON f.date_key = d.date_key
GROUP BY d.annee, d.mois
ORDER BY d.annee, d.mois;

SELECT m.region,
       COUNT(DISTINCT m.magasin_key) AS nb_magasins,
       SUM(f.chiffre_affaires)       AS ca,
       ROUND(100 * SUM(f.chiffre_affaires)
             / SUM(SUM(f.chiffre_affaires)) OVER (), 2) AS part_pct
FROM warehouse.fact_ventes f
JOIN warehouse.dim_magasin m ON f.magasin_key = m.magasin_key
GROUP BY m.region
ORDER BY ca DESC;

SELECT p.categorie,
       COUNT(DISTINCT p.produit_key) AS nb_produits,
       SUM(f.chiffre_affaires)       AS ca,
       ROUND(100 * SUM(f.chiffre_affaires)
             / SUM(SUM(f.chiffre_affaires)) OVER (), 2) AS part_pct
FROM warehouse.fact_ventes f
JOIN warehouse.dim_produit p ON f.produit_key = p.produit_key
GROUP BY p.categorie
ORDER BY ca DESC;

SELECT m.region, p.categorie, SUM(f.chiffre_affaires) AS ca
FROM warehouse.fact_ventes f
JOIN warehouse.dim_magasin m ON f.magasin_key = m.magasin_key
JOIN warehouse.dim_produit p ON f.produit_key = p.produit_key
GROUP BY m.region, p.categorie
ORDER BY m.region, ca DESC;

SELECT p.produit_id, p.nom, p.categorie,
       SUM(f.quantite)         AS quantite_vendue,
       SUM(f.chiffre_affaires) AS ca
FROM warehouse.fact_ventes f
JOIN warehouse.dim_produit p ON f.produit_key = p.produit_key
GROUP BY p.produit_key, p.produit_id, p.nom, p.categorie
ORDER BY quantite_vendue DESC, p.produit_id
LIMIT 10;

SELECT c.client_id, c.nom, c.ville, c.segment,
       COUNT(DISTINCT f.commande_id) AS nb_commandes,
       SUM(f.chiffre_affaires)       AS ca
FROM warehouse.fact_ventes f
JOIN warehouse.dim_client c ON f.client_key = c.client_key
GROUP BY c.client_key, c.client_id, c.nom, c.ville, c.segment
ORDER BY ca DESC, c.client_id
LIMIT 10;


SELECT m.magasin_id, m.nom, SUM(f.marge) AS marge
FROM warehouse.fact_ventes f
JOIN warehouse.dim_magasin m ON f.magasin_key = m.magasin_key
GROUP BY m.magasin_key, m.magasin_id, m.nom
ORDER BY marge DESC;


SELECT COUNT(*)                    AS nb_lignes,
       COUNT(DISTINCT commande_id) AS nb_commandes,
       ROUND(SUM(chiffre_affaires)
             / NULLIF(COUNT(DISTINCT commande_id), 0), 2) AS panier_moyen
FROM warehouse.fact_ventes;


SELECT ROUND(100 * SUM(marge) / NULLIF(SUM(chiffre_affaires), 0), 2) AS taux_marge_pct,
       ROUND(AVG(100 * marge / NULLIF(chiffre_affaires, 0)), 2)      AS moyenne_des_taux_faux
FROM warehouse.fact_ventes;


SELECT RANK() OVER (ORDER BY SUM(f.chiffre_affaires) DESC) AS rang,
       m.nom, m.region, SUM(f.chiffre_affaires) AS ca
FROM warehouse.fact_ventes f
JOIN warehouse.dim_magasin m ON f.magasin_key = m.magasin_key
GROUP BY m.magasin_key, m.nom, m.region
ORDER BY rang;


SELECT d.annee, d.trimestre, d.mois, SUM(f.chiffre_affaires) AS ca
FROM warehouse.fact_ventes f
JOIN warehouse.dim_date d ON f.date_key = d.date_key
GROUP BY ROLLUP (d.annee, d.trimestre, d.mois)
ORDER BY d.annee, d.trimestre, d.mois;


SELECT CASE GROUPING(d.annee, d.trimestre, d.mois)
            WHEN 1 THEN 'Sous-total trimestre'
            WHEN 3 THEN 'Sous-total année'
            WHEN 7 THEN 'TOTAL GLOBAL'
       END AS niveau,
       d.annee, d.trimestre, SUM(f.chiffre_affaires) AS ca
FROM warehouse.fact_ventes f
JOIN warehouse.dim_date d ON f.date_key = d.date_key
GROUP BY ROLLUP (d.annee, d.trimestre, d.mois)
HAVING GROUPING(d.annee, d.trimestre, d.mois) > 0
ORDER BY d.annee, d.trimestre;
