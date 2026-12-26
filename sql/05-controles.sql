
SELECT (SELECT COUNT(*) FROM staging.lignes_commandes) AS source,
       (SELECT COUNT(*) FROM warehouse.fact_ventes)    AS cible;


SELECT COUNT(*) AS incoherences
FROM warehouse.fact_ventes
WHERE chiffre_affaires - cout_total <> marge;

SELECT table_name
FROM information_schema.tables
WHERE table_schema = 'staging'
ORDER BY table_name;

SELECT (SELECT COUNT(*) FROM warehouse.dim_date)    AS dim_date,
       (SELECT COUNT(*) FROM warehouse.dim_client)  AS dim_client,
       (SELECT COUNT(*) FROM warehouse.dim_produit) AS dim_produit,
       (SELECT COUNT(*) FROM warehouse.dim_magasin) AS dim_magasin;

SELECT (SELECT SUM(quantite * prix_unitaire) FROM staging.lignes_commandes) AS ca_source,
       (SELECT SUM(chiffre_affaires) FROM warehouse.fact_ventes)            AS ca_entrepot;

SELECT table_name AS vue
FROM information_schema.views
WHERE table_schema = 'serving'
ORDER BY table_name;
