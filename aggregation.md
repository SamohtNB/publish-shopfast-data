# Agrégation et anonymisation des rapports publiés

## Périmètre et règles communes

Ce document décrit les champs et traitements prévus pour les **quatre rapports agrégés confirmés** : `monthly_sales_reporting`, `country_sales_report`, `product_sales_report` et `product_sales_per_country`.

`monthly_sales_reporting` est déjà décrit dans le dictionnaire du dépôt. Les trois autres rapports sont des propositions de structure. Les rapports hors mensuel couvrent la période de publication définie dans les métadonnées (actuellement `2025-01` à `2026-11`); ils ne contiennent pas de détail par commande.

Aucun identifiant de client, commande, ligne, paiement ou produit ne doit être publié. Les données sources servent aux calculs en amont et ne sont pas incluses dans ces rapports. Les ventes sont calculées selon les règles validées de commandes éligibles, remboursements et réconciliation.

Le seuil **k ≥ 10** s'applique au nombre de personnes distinctes dans chaque cellule publiée, après déduplication et sur la **combinaison complète des dimensions** du rapport. Les valeurs rares peuvent être regroupées en « Autre » ou supprimées; le contrôle k doit être refait après regroupement. Les totaux et autres rapports doivent aussi être vérifiés pour empêcher de retrouver une cellule supprimée par différence. Ce seuil est un contrôle minimum, pas une garantie absolue d'anonymat.

## `monthly_sales_reporting`

Grain actuel : mois × pays × catégorie. Le dictionnaire existant documente ces champs; la diffusion de chaque dimension reste conditionnée aux contrôles de confidentialité.

| Champ du rapport | Opération / traitement | Format ou règle |
|---|---|---|
| `month` | Conserver | Mois au format `YYYY-MM`; date exacte supprimée. |
| `shipping_country` | Conserver seulement si la ventilation est utile | Normaliser le pays; regrouper les pays rares en « Autre » ou supprimer les cellules qui ne satisfont pas k. |
| `product_category` | Conserver seulement si la ventilation est utile | Normaliser casse et espaces; regrouper les catégories rares ou supprimer les cellules qui ne satisfont pas k. |
| `order_count` | Conserver comme mesure agrégée, si utile | Nombre de commandes éligibles distinctes dans la cellule; évaluer le risque de déduction avec les autres totaux. |
| `distinct_customer_count` | Calculer pour la validation; ne pas publier par défaut | Compter les personnes dédupliquées pour vérifier k ≥ 10 sur chaque cellule. Le dictionnaire actuel le prévoit dans le rapport; sa publication doit être confirmée, car le compte interne suffit au contrôle. |
| `sales_amount_eur` | Conserver comme mesure agrégée | Somme des ventes éligibles de la cellule; aucun montant par commande ou paiement. |

## `country_sales_report`

Grain proposé : pays, agrégé sur toute la période de publication.

| Champ du rapport | Opération / traitement | Format ou règle |
|---|---|---|
| `shipping_country` | Conserver après généralisation | Pays normalisé; regrouper en « Autre » ou supprimer toute cellule de pays avec moins de 10 personnes distinctes. |
| `order_count` | Conserver comme mesure agrégée, si utile | Nombre de commandes éligibles distinctes pour le pays publié. |
| `distinct_customer_count` | Calculer pour la validation; ne pas publier par défaut | Utiliser le nombre dédupliqué pour vérifier k ≥ 10; conserver ce résultat dans le rapport de contrôle interne. |
| `sales_amount_eur` | Conserver comme mesure agrégée | Total des ventes éligibles du pays sur la période; aucun montant transactionnel. |

## `product_sales_report`

Grain proposé : catégorie de produit, agrégée sur toute la période. Ne pas publier de résultats par produit individuel.

| Champ du rapport | Opération / traitement | Format ou règle |
|---|---|---|
| `product_category` | Conserver après normalisation | Utiliser la catégorie normalisée, jamais `product_id`, `sku` ou `product_name`; regrouper en « Autre » ou supprimer les cellules rares. |
| `order_count` | Conserver comme mesure agrégée, si utile | Nombre de commandes éligibles distinctes représentées dans la catégorie. |
| `distinct_customer_count` | Calculer pour la validation; ne pas publier par défaut | Vérifier k ≥ 10 après déduplication; garder le décompte dans le rapport de contrôle interne. |
| `sales_amount_eur` | Conserver comme mesure agrégée | Total des ventes éligibles de la catégorie sur la période; aucun prix exact par article ou produit. |

## `product_sales_per_country`

Grain proposé : pays × catégorie de produit, agrégé sur toute la période.

| Champ du rapport | Opération / traitement | Format ou règle |
|---|---|---|
| `shipping_country` | Conserver après normalisation, si la ventilation est utile | Regrouper les pays rares en « Autre » ou supprimer les cellules qui ne satisfont pas le seuil après combinaison avec la catégorie. |
| `product_category` | Conserver après normalisation, si la ventilation est utile | Ne publier que la catégorie, pas d'identifiant ni de nom de produit; regrouper les catégories rares ou supprimer les cellules insuffisamment peuplées. |
| `order_count` | Conserver comme mesure agrégée, si utile | Nombre de commandes éligibles distinctes dans la cellule pays × catégorie. |
| `distinct_customer_count` | Calculer pour la validation; ne pas publier par défaut | Vérifier k ≥ 10 sur la combinaison `(shipping_country, product_category)` après déduplication. |
| `sales_amount_eur` | Conserver comme mesure agrégée | Total des ventes éligibles de la cellule pays × catégorie; aucun montant transactionnel. |

## Champs exclus de tous les rapports publics

Ne pas inclure les identifiants `customer_id`, `order_id`, `order_item_id`, `product_id` ou `payment_id`, les dates exactes, les canaux de vente, les détails de paiement (`method`, `card_last4`), les noms/références de produits (`product_name`, `sku`), les fournisseurs (`supplier`), ni les montants ou prix au niveau d'une commande, d'une ligne, d'un paiement ou d'un produit. Les données détaillées restent en interne pour le calcul et les contrôles.
