# Note méthodologique

## 1. Les trois questions posées aux données

| Type | Objectif | Question | Outil |
|---|---|---|---|
| **Descriptive** | Décrire ce qui s'est passé | Quel est le taux d'incendie ? | Statistiques descriptives |
| **Prédictive** | Anticiper ce qui va arriver | Quel est le risque pour cet hôpital ? | Modélisation supervisée |
| **Causale** | Mesurer l'impact d'une action | Le protocole réduit-il vraiment le risque ? | Estimation causale |

Ces trois niveaux correspondent aux barreaux de l'échelle de Pearl. La modélisation supervisée, même très performante, reste au **barreau 1** (association) : un AUC de 0,90 ne dit rien sur l'effet d'une action. L'ATE relève du **barreau 2** (intervention, opérateur *do*). Le barreau 3 — le contrefactuel individuel — n'est pas identifiable sans hypothèses structurelles supplémentaires.

## 2. Notations

- `i = 1, …, 1200` : les établissements hospitaliers
- `A_i ∈ {0,1}` : indicateur de traitement (protocole de sécurité incendie)
- `Y_i ∈ {0,1}` : survenue d'un incident incendie
- `W_i` : covariables pré-traitement — taille, âge, zone urbaine, score de maintenance

## 3. Le graphe causal

```
                W  (taille · âge · urbain · maintenance)
               ╱                              ╲
              ▼                                ▼
    A (protocole) ──────────────────────►  Y (incident)
              ╲                                ╱
               ╲──────────► damage_cost ◄─────╱
```

Le graphe dicte la sélection des variables :

| Variable | Statut | Décision |
|---|---|---|
| `size`, `age`, `urban`, `maintenance_score` | Confondeurs — causes communes de A et Y | **Inclure** : ils ouvrent une porte dérobée qu'il faut bloquer |
| `damage_cost` | Descendant de A et de Y | **Exclure** : conditionner sur un descendant du traitement introduit un biais |
| `id` | Identifiant | Exclure |

`damage_cost` n'est donc pas écarté par commodité, mais pour une raison de structure causale.

## 4. Le paramètre cible

Pour chaque établissement on définit deux résultats potentiels :

- `Y_i(1)` : le résultat si le protocole est appliqué
- `Y_i(0)` : le résultat s'il ne l'est pas

L'effet causal individuel est `τ_i = Y_i(1) − Y_i(0)`. Un seul des deux termes est observable pour un établissement donné — c'est le **problème fondamental de l'inférence causale**. On estime donc le paramètre moyen :

```
ATE = E[Y(1) − Y(0)]
```

- `ATE < 0` : le protocole réduit le risque
- `ATE = 0` : absence d'effet causal moyen
- `ATE > 0` : effet défavorable

## 5. Hypothèses d'identification

### 5.1 Échangeabilité conditionnelle

```
Y(0), Y(1)  ⫫  A  |  W
```

Conditionnellement aux covariables mesurées, l'attribution du protocole est comme aléatoire. **Non vérifiable à partir des données.** Les confondeurs plausibles non mesurés ici : culture de sécurité, budget de fonctionnement, qualité de l'encadrement. C'est cette hypothèse que l'analyse de sensibilité vient éprouver.

### 5.2 Positivité

```
0  <  P(A = 1 | W)  <  1
```

**Vérifiée sur ces données.** Le score de propension moyen est de 0,197 chez les non traités contre 0,407 chez les traités ; la zone de chevauchement commun s'étend de 0,031 à 0,827 et contient 93,2 % des établissements. Les 6,8 % restants correspondent à des profils quasi jamais traités (petits, récents, bien entretenus) — leur effet sur l'ATE est négligeable, mais la restriction s'imposerait pour une analyse en sous-groupes.

### 5.3 Cohérence

`Y = Y(A)` : « le protocole » désigne la même intervention dans tous les établissements. Un protocole formellement adopté mais non appliqué n'est pas le même traitement — d'où la recommandation d'un contrôle de l'application effective.

### 5.4 SUTVA — absence d'interférence

Le protocole d'un établissement n'affecte pas le risque d'un autre. Plausible ici ; à rediscuter dans un réseau mutualisant ses équipes de maintenance.

## 6. Estimation

### 6.1 g-computation (standardisation)

L'estimateur qui implémente littéralement la définition de l'ATE :

1. Ajuster le GLM logistique sur les données observées
2. Forcer `A = 1` pour les 1 200 établissements, prédire — le monde où tous appliquent le protocole
3. Forcer `A = 0` pour les 1 200 établissements, prédire — le monde où aucun ne l'applique
4. Moyenner chaque prédiction, prendre la différence
5. Bootstrap (2 000 réplications) pour l'intervalle de confiance

Résultats : `E[Y(1)] = 0,195`, `E[Y(0)] = 0,423`, **ATE = −0,228**, IC 95 % [−0,272 ; −0,179].

### 6.2 Note sur le découpage apprentissage / validation

L'estimation causale se fait sur **l'échantillon complet** (n = 1 200), sans split. Le découpage 70/30 appartient au paradigme prédictif — éviter le surapprentissage ; pour un paramètre causal il ne fait que réduire la précision sans corriger aucun biais. Avec du machine learning flexible, la réponse correcte est le *cross-fitting* (Double ML), pas un simple split.

C'est ce qui explique l'écart avec l'estimation de −24,4 points obtenue sur les 840 observations d'apprentissage : simple variabilité d'échantillonnage, la conclusion est inchangée.

### 6.3 Estimateur alternatif — IPW

Pondération par l'inverse de la probabilité de traitement, à partir du score de propension. Résultat : **−0,217**. La convergence avec la g-computation, deux estimateurs de nature différente, renforce la confiance dans l'estimation.

## 7. Odds Ratio ou effet marginal ?

| Mesure | Valeur | IC 95 % |
|---|---|---|
| Odds Ratio | 0,231 | [0,161 ; 0,332] |
| Effet marginal moyen (ATE) | −0,228 | [−0,272 ; −0,179] |

Trois raisons de communiquer l'effet marginal dans un rapport d'audit :

1. **Un OR n'est pas une réduction de risque.** « −76,9 % des odds » sera lu comme « −76,9 % de risque ». La vraie réduction est de 22,8 points.
2. **L'OR n'est pas collapsible** : sa valeur dépend des covariables incluses, même en l'absence de confusion. La différence de risque s'interprète directement en population.
3. **Seule la différence de risque se convertit en euros.**

## 8. Analyse de sensibilité

L'**E-value** répond à la question : quelle force devrait avoir un confondeur non mesuré pour annuler l'effet observé ?

Avec `RR = 0,462`, l'E-value vaut **3,76** sur l'estimation ponctuelle et **2,99** sur la borne de l'intervalle de confiance. Un confondeur non mesuré devrait donc être associé à la fois à l'adoption du protocole et au risque d'incident par un risque relatif d'au moins 3,76, indépendamment des quatre covariables. Une association de cette intensité est peu vraisemblable.

## 9. Traduction financière

**Voie 1 — effet causal direct sur le coût.** Même procédure de g-computation appliquée à `damage_cost`. Résultat : −5 909 par établissement, IC 95 % [−7 898 ; −3 944], soit **5,32 M** sur les 901 établissements non couverts. Aucune hypothèse supplémentaire.

**Voie 2 — décomposition fréquence × gravité.** `0,228 × 18 136 × 901 ≈ 3,72 M`. Cette voie suppose que le protocole agit sur la probabilité d'un incident et non sur sa gravité. **Hypothèse testée** : à incident survenu, le coût moyen est de 17 497 sans protocole contre 20 174 avec, écart non significatif (test de Welch, p = 0,21). L'hypothèse tient.

La convergence des deux voies en ordre de grandeur valide le chiffrage.

## 10. Volet prédictif

Le modèle supervisé conserve son utilité propre : cibler les contrôles. Évalué **sur un jeu de validation** de 360 observations (et non sur les données d'apprentissage) :

| Indicateur | Valeur |
|---|---|
| Exactitude | 75,3 % |
| AUC | 0,790 |
| Sensibilité | 0,551 |
| Spécificité | 0,851 |

La sensibilité de 0,55 au seuil de 0,5 mérite d'être signalée : le modèle manque près d'un incident sur deux. Pour une utilisation en priorisation des tests substantifs, un seuil plus bas serait préférable — arbitrage classique entre faux positifs et faux négatifs.

## 11. Bonnes pratiques

1. Formuler une question causale claire avant toute modélisation
2. Utiliser la modélisation supervisée pour la détection et la priorisation
3. Appliquer des méthodes causales pour la quantification d'impact
4. **Documenter les hypothèses d'identification** — elles constituent le papier de travail
5. **Réaliser des analyses de sensibilité** — une hypothèse non vérifiable doit être éprouvée
6. Intégrer prédiction et causalité dans le rapport d'audit
7. Traduire l'effet en unités monétaires : c'est le chiffre qui déclenche la décision
