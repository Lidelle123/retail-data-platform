

SELECT * FROM commandes ORDER BY commande_id LIMIT 10;
SELECT * FROM lignes_commandes ORDER BY ligne_id LIMIT 10;

SELECT COUNT(*) AS nb_commandes FROM commandes;
SELECT COUNT(*) AS nb_lignes FROM lignes_commandes;

SELECT MIN(date_commande) AS premiere, MAX(date_commande) AS derniere
FROM commandes;

SELECT table_name, column_name, data_type
FROM information_schema.columns
WHERE table_schema = 'public'
ORDER BY table_name, ordinal_position;

SELECT MIN(n) AS mini, ROUND(AVG(n), 2) AS moyenne, MAX(n) AS maxi
FROM (SELECT COUNT(*) AS n FROM lignes_commandes GROUP BY commande_id) t;

SELECT COUNT(*) AS couples_en_double
FROM (SELECT 1 FROM lignes_commandes
      GROUP BY commande_id, produit_id
      HAVING COUNT(*) > 1) t;

SELECT COUNT(*) - COUNT(commande_id)   AS vides_commande_id,
       COUNT(*) - COUNT(client_id)     AS vides_client_id,
       COUNT(*) - COUNT(magasin_id)    AS vides_magasin_id,
       COUNT(*) - COUNT(date_commande) AS vides_date
FROM commandes;

SELECT COUNT(*) - COUNT(ligne_id)      AS vides_ligne_id,
       COUNT(*) - COUNT(commande_id)   AS vides_commande_id,
       COUNT(*) - COUNT(produit_id)    AS vides_produit_id,
       COUNT(*) - COUNT(quantite)      AS vides_quantite,
       COUNT(*) - COUNT(prix_unitaire) AS vides_prix,
       COUNT(*) - COUNT(cout_unitaire) AS vides_cout
FROM lignes_commandes;

SELECT (SELECT COUNT(*) - COUNT(DISTINCT commande_id) FROM commandes)     AS doublons_commandes,
       (SELECT COUNT(*) - COUNT(DISTINCT ligne_id) FROM lignes_commandes) AS doublons_lignes;
