# Anonymisation des données destinées à la publication

je crois que si on suit les opérations tels quels, on aura qu'une table qui n'est pas vide

## Portée et statut

Ce document décrit le traitement cible des cinq tables envisagées dans le périmètre : `orders`, `order_items`, `products`, `payments` et `monthly_sales_reporting`.

Les opérations ci-dessous sont des règles à appliquer à l'export public; elles ne signifient pas que les fichiers sources ont déjà été transformés. Les CSV présents dans `database/` restent des données sources. La publication recommandée se limite à `monthly_sales_reporting`; les autres tables servent uniquement au calcul ou au contrôle interne.

Le terme « supprimer » signifie que le champ ne figure pas dans l'export public. Le seuil **k ≥ 10** se vérifie sur le nombre de personnes distinctes dans chaque cellule publiée, après déduplication et sur la combinaison de toutes les dimensions retenues. Une cellule supprimée ne doit pas pouvoir être reconstituée à partir des totaux ou d'autres ventilations.

## `orders`

| Champ source | Opération prévue pour l'export public | Format ou règle |
|---|---|---|
| `order_id` | Supprimer | Identifiant de commande; ne pas publier ni remplacer par un identifiant pseudonyme. |
| `customer_id` | Supprimer de l'export; conserver en interne pour le calcul | Sert notamment à dédupliquer les personnes et à vérifier k ≥ 10. |
| `order_date` | Transformer pour produire `month` | Ne conserver que le mois au format `YYYY-MM`; ne pas publier la date exacte. |
| `status` | Filtrer en amont, puis supprimer | Seules les commandes éligibles (`delivered`) contribuent aux agrégats; le statut n'est pas publié. |
| `channel` | Supprimer par défaut | Si une ventilation par canal est autorisée ultérieurement, regrouper les canaux rares en « Autre », puis vérifier k sur chaque combinaison complète de dimensions. |
| `shipping_country` | Omettre par défaut; conserver seulement si la ventilation est utile | Normaliser le pays. Regrouper en « Autre » les pays ne satisfaisant pas k ≥ 10 dans les cellules concernées; refaire le contrôle après regroupement. |
| `total_amount_eur` | Ne pas publier par commande; agréger | Contribue au montant mensuel agrégé `sales_amount_eur`, après validation des règles de calcul. |

## `order_items`

| Champ source | Opération prévue pour l'export public | Format ou règle |
|---|---|---|
| `order_item_id` | Supprimer | Identifiant de ligne de commande. |
| `order_id` | Supprimer | Clé permettant de rattacher une ligne à une commande. |
| `product_id` | Supprimer | Identifiant de produit; à utiliser uniquement pour les jointures internes nécessaires au calcul. |
| `quantity` | Ne pas publier par ligne | Utiliser en interne pour calculer les ventes agrégées. |
| `unit_price_eur` | Ne pas publier par ligne | Ne pas exposer les prix exacts des articles commandés; utiliser en interne pour le calcul agrégé et la réconciliation. |

## `products`

| Champ source | Opération prévue pour l'export public | Format ou règle |
|---|---|---|
| `product_id` | Supprimer de l'export agrégé | Identifiant de catalogue; peut rester nécessaire aux jointures internes. |
| `sku` | Supprimer | Référence commerciale non nécessaire aux agrégats. |
| `product_name` | Supprimer de l'export agrégé | Ne pas publier de détail par produit; confidentialité commerciale à confirmer. |
| `category` | Omettre par défaut; conserver seulement comme dimension agrégée si autorisée | Normaliser la casse et les espaces. Vérifier k sur chaque combinaison publiée; regrouper les catégories rares ou supprimer la ventilation si nécessaire. |
| `unit_price_eur` | Supprimer de l'export agrégé | Prix catalogue exact; décision de publication du catalogue réservée à Thomas. À distinguer du calcul du chiffre d'affaires à partir des lignes de commande. |
| `supplier` | Supprimer | Information commerciale; peut aussi identifier une personne physique selon le fournisseur. |
| `is_active` | Supprimer de l'export agrégé | N'est pas nécessaire au rapport de ventes mensuel; à réexaminer seulement si un catalogue distinct est approuvé par Thomas. |

## `payments`

| Champ source | Opération prévue pour l'export public | Format ou règle |
|---|---|---|
| `payment_id` | Supprimer | Identifiant de paiement. |
| `order_id` | Supprimer | Clé de rattachement à une commande et indirectement à un client. |
| `payment_date` | Supprimer de l'export | Ne pas publier de date de paiement au niveau transactionnel. |
| `method` | Supprimer | Détail du moyen de paiement; ne pas publier. |
| `amount` | Supprimer de l'export transactionnel | Peut être utilisé en interne pour la réconciliation; ne pas publier de montant par paiement. |
| `currency` | Supprimer de l'export transactionnel | À utiliser en interne pour valider l'unité des montants. |
| `card_last4` | Supprimer | Information de paiement; ne pas masquer en ne laissant que les derniers chiffres. |
| `status` | Filtrer en interne, puis supprimer | Utiliser uniquement les paiements pertinents à la réconciliation selon les règles validées; ne pas publier le statut par transaction. |

**Décision de publication :** ne pas publier la table `payments`, même après masquage. Elle peut servir uniquement aux contrôles internes de cohérence des montants et des remboursements.

## `monthly_sales_reporting`

| Champ de sortie | Opération prévue pour l'export public | Format ou règle |
|---|---|---|
| `month` | Conserver | Format `YYYY-MM`. Publier le mois uniquement si le groupe satisfait k ≥ 10; sinon supprimer ou regrouper selon une règle documentée. |
| `shipping_country` | Omettre par défaut; dimension facultative | Si conservé, normaliser les valeurs et regrouper les pays rares en « Autre ». Le contrôle k porte sur la cellule complète, pas sur le pays isolément. |
| `product_category` | Omettre par défaut; dimension facultative | Si conservée, normaliser les valeurs et regrouper les catégories rares ou supprimer la ventilation si k n'est pas respecté. |
| `order_count` | Facultatif; omettre si le total des ventes suffit | Si publié, compter les commandes distinctes éligibles et vérifier les risques de divulgation et de déduction avec les autres totaux. |
| `distinct_customer_count` | Ne pas publier; conserver dans le rapport de validation interne | Calculer après déduplication pour vérifier k ≥ 10 sur chaque cellule publiée. |
| `sales_amount_eur` | Conserver sous forme agrégée | Publier le total mensuel, sans montant exact par commande ou paiement. Si des ventilations par pays ou catégorie sont ajoutées, vérifier k et les risques de reconstitution par différence. |

## Export public recommandé

Le périmètre le plus prudent, et suffisant si seul le total mensuel est requis, est :

| Champ public | Format / règle |
|---|---|
| `month` | `YYYY-MM` |
| `sales_amount_eur` | Total des ventes agrégé par mois, calculé selon une définition validée |

Ne pas publier `channel`, `shipping_country` ou `product_category` dans cette version minimale. Si une ventilation est ajoutée, valider k ≥ 10 sur chaque combinaison complète de dimensions et appliquer une suppression complémentaire lorsque les totaux permettraient de retrouver une valeur masquée.
