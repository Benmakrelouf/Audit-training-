# Améliorations — *Modélisation et Estimation Causale en Audit*

Contenu prêt à intégrer dans votre présentation. Les diapositives sont numérotées A à L ; l'ordre d'insertion recommandé est indiqué à la fin.

---

## Diapositive A — Ce que l'auditeur aurait conclu sans modèle causal

> **À placer juste après la diapositive « Statistiques descriptives ». C'est le pivot de tout l'exposé.**

**Le protocole de sécurité incendie est-il efficace ?**

| Approche | Résultat | Odds Ratio | Effet estimé |
|---|---|---|---|
| **Lecture brute des données** (comparaison des taux) | 35,7 % vs 33,8 % | ≈ 0,92 | **−1,9 point** |
| **Estimation causale** (ajustée sur les confondeurs) | — | 0,256 | **−24,4 points** |

**Conclusion d'audit n° 1 (lecture brute)**
« Le protocole n'a pas d'effet mesurable. Le déploiement généralisé ne se justifie pas. »

**Conclusion d'audit n° 2 (estimation causale)**
« Le protocole réduit le risque d'incident de 24,4 points de pourcentage. Le déploiement est prioritaire. »

> **Même jeu de données. Deux recommandations opposées. Une seule est valide.**

---

## Diapositive B — Pourquoi un tel écart ? Le biais d'allocation du contrôle

**Le protocole n'a pas été attribué au hasard.**

| Caractéristique | Sans protocole (n = 901) | Avec protocole (n = 299) | Écart |
|---|---|---|---|
| Nombre de lits (taille) | *à compléter* | *à compléter* | *à compléter* |
| Âge du bâtiment | *à compléter* | *à compléter* | *à compléter* |
| Zone urbaine (%) | *à compléter* | *à compléter* | *à compléter* |
| Score de maintenance | *à compléter* | *à compléter* | *à compléter* |
| **Taux d'incident observé** | **35,7 %** | **33,8 %** | **−1,9 pt** |
| **Coût moyen des dommages** | **6 253 k€** | **6 814 k€** | **+561 k€** |

*(Le script R fourni remplit ce tableau automatiquement, avec les différences standardisées.)*

**Mécanisme** — Les établissements équipés du protocole sont ceux qui étaient déjà les plus exposés : plus grands, plus anciens, urbains, moins bien entretenus. Le contrôle a été déployé **là où le risque était le plus élevé**.

**Conséquence** — La comparaison brute mélange deux effets de sens contraire : l'effet protecteur du protocole et le sur-risque structurel des établissements qui l'ont adopté. Les deux s'annulent presque, d'où l'illusion d'un contrôle inutile.

> **Leçon d'audit généralisable** : les contrôles renforcés sont toujours placés sur les processus à risque élevé. Toute évaluation « avec / sans contrôle » non ajustée **sous-estime systématiquement** l'efficacité des contrôles efficaces. C'est le biais le plus fréquent dans l'évaluation des dispositifs de maîtrise des risques.

---

## Diapositive C — Le graphe causal (DAG) du problème

**Structure à représenter :**

```
        ┌──────────────────────────────────────┐
        │   W  (confondeurs pré-traitement)    │
        │   taille · âge · urbain · maintenance│
        └──────┬───────────────────────┬───────┘
               │                       │
               ▼                       ▼
    A (protocole) ──────────────►  Y (incident)
               │                       │
               └───────────┬───────────┘
                           ▼
              damage_cost (coût des dommages)
```

**Ce que le graphe impose :**

| Variable | Statut | Décision |
|---|---|---|
| `size`, `age`, `urban`, `maintenance_score` | Confondeurs (causes communes de A et Y) | **À inclure** — ils ouvrent une porte dérobée (*backdoor*) qu'il faut bloquer |
| `damage_cost` | Conséquence de A et de Y (variable post-traitement) | **À exclure** — l'inclure comme covariable biaiserait l'estimation |
| `id` | Identifiant | À exclure |

> C'est la justification formelle de votre étape de sélection de variables : on n'exclut pas `damage_cost` par commodité, mais parce que conditionner sur un descendant du traitement introduit un biais.

---

## Diapositive D — Les hypothèses d'identification

**Sans ces quatre hypothèses, le chiffre de −24,4 points n'a aucune interprétation causale.**

**1. Échangeabilité conditionnelle** (absence de confusion résiduelle)
*Y(0), Y(1) ⫫ A | W*
Conditionnellement à la taille, l'âge, la localisation et le score de maintenance, l'attribution du protocole est comme aléatoire.
→ *Risque dans notre cas* : la culture de sécurité, le budget de fonctionnement ou la qualité de l'encadrement ne sont pas mesurés et influencent probablement à la fois l'adoption du protocole et la survenue d'incidents. **Hypothèse non vérifiable — d'où l'analyse de sensibilité (diapositive I).**

**2. Positivité / chevauchement**
*0 < P(A = 1 | W) < 1*
Pour tout profil d'hôpital, il existe des établissements traités et non traités.
→ *Vérifiable* : distribution du score de propension (diapositive H).

**3. Cohérence (consistency)**
Le résultat observé chez un traité est bien son résultat potentiel sous traitement : « le protocole » désigne la même intervention dans tous les établissements.
→ *Risque* : un protocole formellement adopté mais non appliqué n'est pas le même traitement.

**4. SUTVA — absence d'interférence**
Le protocole d'un hôpital n'affecte pas le risque d'un autre.
→ *Plausible ici*, mais à discuter dans un réseau hospitalier partageant des équipes de maintenance.

> **En audit, ces quatre hypothèses constituent le papier de travail de l'estimation causale. Elles doivent être documentées, pas supposées.**

---

## Diapositive E — L'échelle de la causalité (Pearl)

| Barreau | Question type | Outil | Question d'audit correspondante |
|---|---|---|---|
| **1. Association** *P(Y \| A)* | Que voit-on ? | Corrélation, tableaux croisés, scoring ML | « Les hôpitaux avec protocole ont-ils moins d'incidents ? » |
| **2. Intervention** *P(Y \| do(A))* | Que se passe-t-il si j'agis ? | Randomisation, g-computation, IPW, Double ML | « Si je déployais le protocole partout, le risque baisserait-il ? » |
| **3. Contrefactuel** *P(Y_a \| A = a′, Y = y′)* | Que se serait-il passé sinon ? | Modèles causaux structurels | « Cet incendie aurait-il eu lieu si cet hôpital avait appliqué le protocole ? » |

**Précision importante** : l'ATE que nous estimons est une quantité de **barreau 2** (effet d'une intervention en population). Le barreau 3 concerne le contrefactuel *individuel*, non identifiable sans hypothèses supplémentaires.

**Le piège** : la modélisation supervisée, même très performante (Random Forest, réseaux de neurones), reste au barreau 1. Un AUC de 0,90 ne dit rien sur l'effet d'une action.

---

## Diapositive F — Odds Ratio ou effet marginal ? Ne pas confondre les deux

| Mesure | Valeur | IC 95 % | Interprétation |
|---|---|---|---|
| **Odds Ratio** | 0,256 | [0,165 ; 0,392] | Le protocole divise la **cote** de survenue par 3,9 |
| **AME / ATE** | **−0,244** | **[−0,315 ; −0,173]** | Le protocole réduit la **probabilité** d'incident de **24,4 points de pourcentage** |

**Trois raisons de communiquer l'AME et non l'OR dans un rapport d'audit :**

1. **Un OR n'est pas une réduction de risque.** « −74,4 % des odds » sera systématiquement lu comme « −74,4 % de risque » par un comité d'audit. C'est faux.
2. **L'OR n'est pas collapsible** : sa valeur dépend des covariables incluses, même en l'absence de confusion. La différence de risque, elle, s'interprète directement en population.
3. **Seule la différence de risque se convertit en euros** : 24,4 points × nombre d'établissements × coût moyen d'un incident = impact financier (diapositive J).

> Conservez l'OR pour la lecture du modèle, présentez l'AME pour la décision.

---

## Diapositive G — L'estimateur : g-computation (standardisation)

**Le calcul qui implémente littéralement votre définition de l'ATE.**

`ATE = E[Y(1)] − E[Y(0)]`

| Étape | Opération | Ce que cela simule |
|---|---|---|
| 1 | Ajuster le GLM sur les données observées | Apprendre la relation Y ~ (A, W) |
| 2 | Forcer `fire_safety_protocol = 1` **pour les 1 200 hôpitaux**, prédire | Le monde où tous appliquent le protocole |
| 3 | Forcer `fire_safety_protocol = 0` **pour les 1 200 hôpitaux**, prédire | Le monde où aucun ne l'applique |
| 4 | Moyenner chaque prédiction, prendre la différence | L'effet causal moyen |
| 5 | Bootstrap (1 000 réplications) | Intervalle de confiance |

```r
gcomp <- function(modele, donnees) {
  d1 <- donnees; d1$fire_safety_protocol <- 1
  d0 <- donnees; d0$fire_safety_protocol <- 0
  mean(predict(modele, newdata = d1, type = "response")) -
  mean(predict(modele, newdata = d0, type = "response"))
}
```

> **Message pédagogique** : les étapes 2 et 3 construisent explicitement les deux mondes de la diapositive « Problème fondamental de l'inférence causale ». Le modèle statistique sert à **estimer le contrefactuel non observé**, pas à prédire.

**Point méthodologique à souligner** : l'estimation causale se fait sur **l'échantillon complet (n = 1 200)**, sans découpage apprentissage / validation. Le découpage 70/30 appartient au paradigme prédictif (éviter le surapprentissage) ; pour un paramètre causal, il réduit inutilement la précision. Si l'on souhaite utiliser du machine learning flexible, on recourt au *cross-fitting* (Double ML), pas à un simple split.

---

## Diapositive H — Vérifier la positivité : chevauchement des scores de propension

**Question** : existe-t-il, pour chaque profil d'hôpital, des établissements traités et non traités ?

À projeter : **deux courbes de densité superposées** du score de propension *P(A = 1 | W)*, une par groupe.

| Diagnostic | Lecture | Conséquence |
|---|---|---|
| Les deux distributions se recouvrent largement | Positivité satisfaite | ATE estimable sur l'ensemble de la population |
| Zones sans chevauchement | Certains profils ne sont jamais (ou toujours) traités | Restreindre l'estimation à la zone commune, ou cibler l'ATT plutôt que l'ATE |

> Cette diapositive est le pendant vérifiable de l'hypothèse n° 2. Elle est attendue par tout relecteur méthodologique — et elle est absente de la plupart des présentations sur le sujet.

---

## Diapositive I — Robustesse et sensibilité à la confusion non mesurée

**1. Robustesse à la spécification**

| Modèle | AIC | AME | IC 95 % |
|---|---|---|---|
| GLM linéaire | 906,99 | −0,2437 | [−0,315 ; −0,173] |
| GLM + termes quadratiques `I(size²)`, `I(age²)` | 907,02 | −0,2445 | [−0,316 ; −0,173] |
| IPW (score de propension) | — | *à compléter* | *à compléter* |

**Lecture correcte** : ΔAIC = 0,03 — les deux spécifications sont **statistiquement indiscernables**, et les deux AME diffèrent de 0,0008. Ce n'est donc pas un problème de sélection de modèle, c'est un **résultat de robustesse** : la conclusion causale ne dépend pas de la forme fonctionnelle retenue.

> ⚠️ *Correction à apporter à votre deck actuel* : la formulation « on retient le modèle non-ajusté car il a un AIC plus faible » suggère à tort qu'un ΔAIC de 0,03 permet de trancher. Reformulez en résultat de robustesse.

**2. Analyse de sensibilité — E-value**

Question : quelle force devrait avoir un confondeur non mesuré (culture de sécurité, budget…) pour annuler l'effet observé ?

*E-value = à calculer par le script.* Interprétation type : « un confondeur non mesuré devrait être associé à la fois à l'adoption du protocole et au risque d'incident par un risque relatif d'au moins **X**, indépendamment des covariables mesurées, pour ramener l'effet à zéro. »

> Cette diapositive répond au point 5 de votre propre liste de bonnes pratiques (« réaliser des analyses de sensibilité »), qui n'est actuellement pas mis en pratique dans l'exposé.

---

## Diapositive J — Traduction financière : la conclusion d'audit

**Deux voies de chiffrage.**

**Voie 1 (recommandée) — estimer directement l'effet causal sur le coût**
Même procédure de g-computation, en remplaçant `fire_incident` par `damage_cost`. On obtient l'économie moyenne par établissement, sans hypothèse supplémentaire.

**Voie 2 (approximation, pour vérification croisée)**

| Élément | Valeur | Source |
|---|---|---|
| Réduction du risque d'incident (ATE) | 24,4 points | Estimation causale |
| Coût moyen d'un incident | *à calculer* | `mean(damage_cost[fire_incident == 1])` |
| Établissements non encore couverts | 901 | Données |
| **Économie annuelle attendue d'un déploiement généralisé** | **0,244 × 901 × coût moyen par incident** | Calcul |

> ⚠️ **Deux mises en garde à conserver sur la diapositive.**
> **(a)** La voie 2 suppose que le protocole agit uniquement sur la *probabilité* d'un incident et non sur sa *gravité*. Cette hypothèse est testable : comparez le coût moyen conditionnel aux incidents entre groupes. Si elle est fausse, seule la voie 1 est valide.
> **(b)** Vérifiez l'unité de `damage_cost` dans votre simulation. Les valeurs (4 000 à 19 000, libellées k€) impliquent un coût de 4 à 19 M€ par incident, ce qui est élevé pour un sinistre hospitalier moyen. Si l'unité réelle est l'euro, tous les montants du deck doivent être révisés — un comité d'audit relèvera immédiatement l'incohérence.

**Formulation de la recommandation finale :**

> *« Le protocole de sécurité incendie réduit la probabilité d'incident de 24,4 points de pourcentage (IC 95 % : 17,3 à 31,5), soit une économie estimée de [montant] sur le périmètre des 901 établissements non encore couverts. Cet effet est robuste à la spécification du modèle et ne serait annulé que par un facteur de confusion non mesuré d'une intensité supérieure à [E-value]. Nous recommandons le déploiement généralisé, assorti d'un contrôle de l'application effective du protocole. »*

C'est la phrase que le comité d'audit retiendra. Elle contient un effet, une incertitude, une valeur financière, une condition de validité et une action.

---

## Diapositive K — Limites de l'étude

| Limite | Portée | Atténuation |
|---|---|---|
| **Données simulées** | L'exercice démontre la méthode, non l'efficacité réelle d'un protocole | À annoncer dès la diapositive de présentation du jeu de données |
| **Confusion non mesurée** | Hypothèse centrale, non vérifiable | Analyse de sensibilité (E-value) |
| **Données transversales** | Pas d'antériorité mesurée du protocole par rapport aux incidents | Privilégier un suivi longitudinal ou un *difference-in-differences* |
| **Traitement binaire** | « Protocole appliqué » ≠ intensité ou qualité d'application | Mesurer un niveau de conformité plutôt qu'un indicateur 0/1 |
| **Hétérogénéité non explorée** | L'ATE masque des effets différenciés selon la taille ou l'âge | Causal Forest (Wager & Athey, 2018), déjà en bibliographie |

> Une diapositive de limites **renforce** la crédibilité de l'exposé. Son absence est le principal signal d'alerte pour un relecteur méthodologique.

---

## Diapositive L — Cohérence à rétablir dans le deck existant

**Promesses non tenues à corriger** (l'auditoire remarquera les écarts) :

| Élément annoncé | Où | État actuel | Action |
|---|---|---|---|
| Random Forest | Schéma « Processus de modélisation » | Aucun résultat présenté | Ajouter les résultats (AUC sur le test) ou retirer du schéma |
| Perceptron multicouches | Schéma « Processus de modélisation » | Aucun résultat présenté | Idem |
| S-Learner, Double ML, TMLE | Diapositive « Pourquoi R » | Jamais utilisés | Retirer, ou ajouter une diapositive d'ouverture « pour aller plus loin » |
| Analyse de sensibilité | Bonnes pratiques, point 5 | Non réalisée | Diapositive I |
| Documentation des hypothèses | Bonnes pratiques, point 4 | Seul SUTVA est cité | Diapositive D |
| Échelle de Pearl, niveau 3 | Diapositive « Comment répondre » | Invoquée sans être présentée | Diapositive E |

---

## Ordre d'insertion recommandé

```
[existant] Introduction · Types de questions · Association vs causalité · Quiz chocolat
[NOUVEAU] E — Échelle de la causalité (remplace/complète « Comment répondre »)
[existant] Qu'est-ce que la causalité · Prédiction vs estimation causale
[existant] Notations · Modèle causal · Résultats potentiels · Problème fondamental
[NOUVEAU] C — DAG du problème
[NOUVEAU] D — Hypothèses d'identification
[existant] Application aux hôpitaux · Jeu de données (⚠ mentionner « simulé »)
[existant] Statistiques descriptives
[NOUVEAU] A — Ce que l'auditeur aurait conclu sans modèle causal   ◄── pivot
[NOUVEAU] B — Le biais d'allocation du contrôle
[existant] GLM : principe · code · résultats
[existant] Matrice de confusion (⚠ à recalculer sur le jeu de test)
[NOUVEAU] H — Chevauchement / positivité
[NOUVEAU] G — g-computation
[existant] Odds Ratios
[NOUVEAU] F — OR ou effet marginal ?
[existant] Estimation du paramètre causal (AME)
[NOUVEAU] I — Robustesse et sensibilité
[NOUVEAU] J — Traduction financière
[NOUVEAU] K — Limites
[existant] Synthèse et bonnes pratiques · Références
```

---

## Corrections de forme (rappel)

**Lisibilité** — Les captures RStudio en thème sombre sont illisibles en projection. Remplacez-les par des blocs de code sur fond clair, réduits aux lignes essentielles, et par des tableaux de résultats reformatés. Même remarque pour l'infographie « Pourquoi R », trop dense.

**À nettoyer** — Cadre vidéo noir vide ; colonne de texte vertical aux retours à la ligne hasardeux ; double commentaire (72 % et 74 %) sur la diapositive matrice de confusion ; `attach(data)` à supprimer du code (c'est la source des avertissements de masquage affichés).

**Coquilles** — *intéligence* → intelligence · *Appercu* → Aperçu · *apprentisage* → apprentissage · *Discription* → Description · *Interpretation* → Interprétation · *Modele* → Modèle · *meusure* → mesure · *distortion* → distorsion · *Aplliquer* → Appliquer · *garnatir* → garantir · *Éffet* → Effet · *Confision* → Confusion · *Lé précision* → La précision · *legerement superieur* → légèrement supérieur · *Le Modèle à un score* → Le modèle **a** un score · *l'intéressent* pour *intressent*
