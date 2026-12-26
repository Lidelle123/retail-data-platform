{{ config(materialized='view') }}

SELECT
    produit_id,
    produit,
    categorie,

    SUM(quantite) AS quantite_vendue,

    SUM(chiffre_affaires) AS ca_total,

    SUM(marge) AS marge_totale

FROM {{ ref('ventes_enrichies') }}

GROUP BY
    produit_id,
    produit,
    categorie