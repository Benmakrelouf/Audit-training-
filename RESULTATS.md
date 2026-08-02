# Résultats sur les données réelles

*1 200 établissements · `Donnees_Simulees_Hopitaux_Risque_Incendie.xlsx` · estimations sur l'échantillon complet, IC 95 % par bootstrap (2 000 réplications).*

## 1. L'effet causal

| Estimateur | Effet | IC 95 % |
|---|---|---|
| Comparaison brute (naïf) | **−2,0 points** | — |
| g-computation, GLM linéaire | **−22,8 points** | [−27,2 ; −17,9] |
| g-computation, + termes quadratiques | −22,8 points | [−27,2 ; −17,9] |
| IPW (score de propension) | −21,7 points | — |

Risques standardisés : E[Y(1)] = 0,195 · E[Y(0)] = 0,423 · RR = 0,462
Odds Ratio ajusté : 0,231 [0,161 ; 0,332]

**Correction importante.** Votre deck annonce −24,4 points. Ce chiffre provenait de l'AME calculé sur les 840 observations d'apprentissage. Sur l'échantillon complet, l'estimation est de **−22,8 points**. L'écart est de la simple variabilité d'échantillonnage — la conclusion est inchangée, mais le chiffre à publier est celui de l'échantillon complet. Même remarque pour l'Odds Ratio : 0,231 et non 0,256.

## 2. Le biais d'allocation — confirmé

| Caractéristique | Sans protocole (n = 901) | Avec protocole (n = 299) | SMD |
|---|---|---|---|
| Nombre de lits | 228,5 | 317,2 | +0,66 |
| Âge du bâtiment | 33,2 ans | 44,0 ans | +0,63 |
| Zone urbaine | 62,5 % | 69,9 % | +0,16 |
| Score de maintenance | 73,8 | 65,6 | −0,48 |

Les quatre écarts dépassent le seuil de 0,10, trois d'entre eux largement. Le protocole a bien été déployé sur les établissements structurellement les plus exposés — exactement le mécanisme décrit sur la diapositive B, désormais démontré et non plus supposé.

## 3. Positivité

Score de propension moyen : 0,197 sans protocole contre 0,407 avec.
Zone de chevauchement commun : [0,031 ; 0,827], couvrant **93,2 %** des établissements. L'hypothèse est satisfaite ; l'ATE est estimable sur la population entière.

## 4. Sensibilité

**E-value = 3,76** (2,99 sur la borne de l'intervalle de confiance). Un confondeur non mesuré devrait être associé à la fois à l'adoption du protocole et au risque d'incident par un risque relatif d'au moins 3,76, indépendamment des quatre covariables, pour annuler l'effet. C'est une exigence forte : la conclusion est solide.

## 5. Impact financier

| | Économie par établissement | Sur les 901 non couverts |
|---|---|---|
| Voie 1 — effet causal direct sur le coût | 5 909 [3 944 ; 7 898] | **5,32 M** |
| Voie 2 — 22,8 % × coût moyen par incident (18 136) | 4 126 | **3,72 M** |

Les deux voies convergent en ordre de grandeur, ce qui valide le chiffrage.

**L'hypothèse de la voie 2 est vérifiée** : à incident survenu, le coût moyen est de 17 497 sans protocole contre 20 174 avec, un écart non significatif (Welch, p = 0,21). Le protocole agit sur la fréquence, pas sur la gravité.

**Unité à corriger.** Coût médian par incident 11 799, maximum 124 554. Libellées en k€ comme dans votre tableau de description, ces valeurs signifieraient 11,8 M€ par sinistre médian et 124 M€ au maximum. L'unité est presque certainement l'euro.

## 6. Volet prédictif

Sur un jeu de validation de 360 observations : exactitude 75,3 %, **AUC 0,790**, sensibilité 0,551, spécificité 0,851. Votre chiffre de 74 % était mesuré sur les données d'apprentissage ; la performance réelle hors échantillon est équivalente. La sensibilité de 0,55 mérite d'être signalée : le modèle rate près d'un incident sur deux au seuil de 0,5.

