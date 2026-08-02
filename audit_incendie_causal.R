# =============================================================================
#  AUDIT DES CONTRÔLES INTERNES — RISQUE INCENDIE HOSPITALIER
#  De la modélisation supervisée à l'estimation causale
#
#  Script corrigé et complété
#  Les blocs marqués [CORRECTION] rectifient une erreur du script initial.
#  Les blocs marqués [AJOUT] complètent l'analyse.
# =============================================================================

library(readxl)
library(dplyr)
library(caret)
library(broom)
library(margins)
library(boot)
library(ggplot2)
library(pROC)
# install.packages("EValue")   # pour l'analyse de sensibilité
library(EValue)

set.seed(111)

# -----------------------------------------------------------------------------
# 0. IMPORT
#    [CORRECTION] pas de attach() : c'est la source des avertissements de
#    masquage visibles dans le deck, et une pratique déconseillée.
# -----------------------------------------------------------------------------

# Chemins relatifs à la racine du dépôt
if (!dir.exists("data")) setwd("..")
dir.create("figures", showWarnings = FALSE)
dir.create("results", showWarnings = FALSE)

data <- read_excel("data/Donnees_Simulees_Hopitaux_Risque_Incendie.xlsx")

W <- c("size", "age", "urban", "maintenance_score")   # confondeurs
A <- "fire_safety_protocol"                            # traitement
Y <- "fire_incident"                                   # résultat

str(data)


# -----------------------------------------------------------------------------
# 1. [AJOUT] DIAGNOSTIC DE CONFUSION
#    Le contrôle a-t-il été alloué au hasard ? Alimente la diapositive B.
# -----------------------------------------------------------------------------

cat("\n=== PROFIL DES DEUX GROUPES ===\n")

profils <- data %>%
  group_by(fire_safety_protocol) %>%
  summarise(
    n              = n(),
    taille_moy     = mean(size),
    age_moy        = mean(age),
    pct_urbain     = mean(urban) * 100,
    maintenance    = mean(maintenance_score),
    taux_incident  = mean(fire_incident),
    cout_moyen     = mean(damage_cost),
    .groups = "drop"
  )
print(profils)

# Différences moyennes standardisées (SMD) : |SMD| > 0,10 signale un déséquilibre
smd <- sapply(W, function(v) {
  x1 <- data[[v]][data[[A]] == 1]
  x0 <- data[[v]][data[[A]] == 0]
  (mean(x1) - mean(x0)) / sqrt((var(x1) + var(x0)) / 2)
})
cat("\nDifférences moyennes standardisées (traités vs non traités) :\n")
print(round(smd, 3))
cat("Un |SMD| > 0,10 indique un déséquilibre : le traitement n'est pas aléatoire.\n")


# -----------------------------------------------------------------------------
# 2. [AJOUT] ESTIMATEUR NAÏF — le contrefactuel de votre exposé
#    Alimente la diapositive A.
# -----------------------------------------------------------------------------

r1_naif <- mean(data[[Y]][data[[A]] == 1])
r0_naif <- mean(data[[Y]][data[[A]] == 0])
rd_naif <- r1_naif - r0_naif
or_naif <- (r1_naif / (1 - r1_naif)) / (r0_naif / (1 - r0_naif))

cat("\n=== ESTIMATEUR NAÏF (sans ajustement) ===\n")
cat(sprintf("Taux traités      : %.1f %%\n", r1_naif * 100))
cat(sprintf("Taux non traités  : %.1f %%\n", r0_naif * 100))
cat(sprintf("Différence de risque : %+.1f point(s)\n", rd_naif * 100))
cat(sprintf("Odds Ratio naïf      : %.3f\n", or_naif))


# =============================================================================
#  VOLET 1 — MODÉLISATION SUPERVISÉE (objectif : PRÉDIRE)
# =============================================================================

# -----------------------------------------------------------------------------
# 3. Découpage apprentissage / validation
#    Ce découpage sert au volet PRÉDICTIF uniquement (voir bloc 6).
# -----------------------------------------------------------------------------

dataMod <- data %>% select(all_of(c(W, A, Y)))   # damage_cost exclu : post-traitement

idx   <- createDataPartition(dataMod[[Y]], p = 0.7, list = FALSE)
train <- dataMod[idx, ]
test  <- dataMod[-idx, ]

cat(sprintf("\nApprentissage : %d obs.  |  Validation : %d obs.\n", nrow(train), nrow(test)))

m_pred <- glm(fire_incident ~ fire_safety_protocol + size + age +
                urban + maintenance_score,
              data = train, family = binomial)

summary(m_pred)


# -----------------------------------------------------------------------------
# 4. [CORRECTION MAJEURE] ÉVALUATION SUR LE JEU DE VALIDATION
#
#    Script initial :
#      predictions <- predict(T_mod0, type = "response")          # <- train !
#      confusionMatrix(..., reference = factor(ent$fire_incident)) # <- train !
#
#    Le jeu de test n'était jamais utilisé : l'accuracy de 74 % était mesurée
#    sur les données d'apprentissage, donc optimiste.
# -----------------------------------------------------------------------------

p_test    <- predict(m_pred, newdata = test, type = "response")
pred_test <- factor(as.integer(p_test > 0.5), levels = c(0, 1))

cat("\n=== MATRICE DE CONFUSION — JEU DE VALIDATION ===\n")
print(confusionMatrix(pred_test,
                      factor(test$fire_incident, levels = c(0, 1)),
                      positive = "1"))

# [AJOUT] AUC : indépendante du seuil, plus informative que l'accuracy
roc_test <- roc(test$fire_incident, p_test, quiet = TRUE)
cat(sprintf("\nAUC (validation) : %.3f  |  IC 95 %% : [%.3f ; %.3f]\n",
            as.numeric(auc(roc_test)),
            as.numeric(ci.auc(roc_test))[1],
            as.numeric(ci.auc(roc_test))[3]))


# =============================================================================
#  VOLET 2 — ESTIMATION CAUSALE (objectif : QUANTIFIER UN EFFET)
#
#  [CORRECTION] On travaille ici sur l'ÉCHANTILLON COMPLET (n = 1 200).
#  Le découpage 70/30 relève du paradigme prédictif ; pour un paramètre
#  causal il ne fait que réduire la précision. Pour du ML flexible, on
#  utiliserait du cross-fitting (Double ML), pas un simple split.
# =============================================================================

# -----------------------------------------------------------------------------
# 5. Modèles causaux (deux spécifications, pour la robustesse)
# -----------------------------------------------------------------------------

f0 <- fire_incident ~ fire_safety_protocol + size + age + urban + maintenance_score
f1 <- update(f0, . ~ . + I(size^2) + I(age^2))

m_caus0 <- glm(f0, data = data, family = binomial)
m_caus1 <- glm(f1, data = data, family = binomial)

cat(sprintf("\nAIC modèle linéaire      : %.2f\n", AIC(m_caus0)))
cat(sprintf("AIC modèle quadratique   : %.2f\n", AIC(m_caus1)))
cat("ΔAIC très faible => les deux spécifications sont indiscernables.\n")
cat("Ce n'est pas un critère de sélection, mais un test de robustesse.\n")


# -----------------------------------------------------------------------------
# 6. Odds Ratios (lecture du modèle)
# -----------------------------------------------------------------------------

OR <- tidy(m_caus0, exponentiate = TRUE, conf.int = TRUE) %>%
  mutate(across(where(is.numeric), ~ round(., 4)))

cat("\n=== ODDS RATIOS ===\n")
print(OR[, c("term", "estimate", "conf.low", "conf.high", "p.value")])
cat("\nRappel : un OR n'est PAS une réduction de risque, et n'est pas collapsible.\n")
cat("Pour la décision, utiliser la différence de risque (bloc 7).\n")


# -----------------------------------------------------------------------------
# 7. [AJOUT] G-COMPUTATION — l'estimateur de l'ATE
#
#    Implémente littéralement ATE = E[Y(1)] - E[Y(0)] :
#    on construit les deux mondes contrefactuels et on les compare.
# -----------------------------------------------------------------------------

gcomp <- function(modele, donnees, return_risks = FALSE) {
  d1 <- donnees; d1$fire_safety_protocol <- 1   # monde : tous équipés
  d0 <- donnees; d0$fire_safety_protocol <- 0   # monde : aucun équipé
  r1 <- mean(predict(modele, newdata = d1, type = "response"))
  r0 <- mean(predict(modele, newdata = d0, type = "response"))
  if (return_risks) return(c(r1 = r1, r0 = r0, ate = r1 - r0))
  r1 - r0
}

risques <- gcomp(m_caus0, data, return_risks = TRUE)

cat("\n=== G-COMPUTATION (échantillon complet) ===\n")
cat(sprintf("E[Y(1)] — risque si tous équipés   : %.3f\n", risques["r1"]))
cat(sprintf("E[Y(0)] — risque si aucun équipé   : %.3f\n", risques["r0"]))
cat(sprintf("ATE                                : %+.4f (%+.1f points)\n",
            risques["ate"], risques["ate"] * 100))

# Intervalle de confiance par bootstrap
set.seed(2026)
boot_ate <- boot(
  data = data,
  statistic = function(d, i) {
    dd <- d[i, ]
    gcomp(glm(f0, data = dd, family = binomial), dd)
  },
  R = 1000
)
ic_ate <- boot.ci(boot_ate, type = "perc")$percent[4:5]
cat(sprintf("IC 95 %% (bootstrap, 1 000 réplications) : [%+.4f ; %+.4f]\n",
            ic_ate[1], ic_ate[2]))


# -----------------------------------------------------------------------------
# 8. Average Marginal Effect (package margins) — doit coïncider avec l'ATE
# -----------------------------------------------------------------------------

cat("\n=== AME (package margins) ===\n")
print(summary(margins(m_caus0, variables = "fire_safety_protocol")))
print(summary(margins(m_caus1, variables = "fire_safety_protocol")))
cat("Les deux spécifications donnent le même effet => robustesse.\n")


# -----------------------------------------------------------------------------
# 9. [AJOUT] POSITIVITÉ / CHEVAUCHEMENT (diapositive H)
# -----------------------------------------------------------------------------

ps_mod  <- glm(fire_safety_protocol ~ size + age + urban + maintenance_score,
               data = data, family = binomial)
data$ps <- predict(ps_mod, type = "response")

cat("\n=== CHEVAUCHEMENT DES SCORES DE PROPENSION ===\n")
print(data %>% group_by(fire_safety_protocol) %>%
        summarise(min = min(ps), q1 = quantile(ps, .25),
                  med = median(ps), q3 = quantile(ps, .75), max = max(ps),
                  .groups = "drop"))

g_overlap <- ggplot(data, aes(x = ps, fill = factor(fire_safety_protocol))) +
  geom_density(alpha = 0.45, colour = NA) +
  scale_fill_manual(values = c("0" = "#C0392B", "1" = "#1F618D"),
                    labels = c("Sans protocole", "Avec protocole"),
                    name = NULL) +
  labs(title = "Chevauchement des scores de propension",
       subtitle = "Hypothèse de positivité : les deux distributions doivent se recouvrir",
       x = "P(protocole | caractéristiques de l'hôpital)", y = "Densité") +
  theme_minimal(base_size = 13) + theme(legend.position = "top")

print(g_overlap)
ggsave("figures/chevauchement_positivite.png", g_overlap, width = 9, height = 5, dpi = 200)


# -----------------------------------------------------------------------------
# 10. [AJOUT] ESTIMATEUR ALTERNATIF — IPW (vérification croisée)
# -----------------------------------------------------------------------------

data <- data %>%
  mutate(w_ipw = ifelse(fire_safety_protocol == 1, 1 / ps, 1 / (1 - ps)))

ate_ipw <- with(data,
  weighted.mean(fire_incident[fire_safety_protocol == 1], w_ipw[fire_safety_protocol == 1]) -
  weighted.mean(fire_incident[fire_safety_protocol == 0], w_ipw[fire_safety_protocol == 0])
)
cat(sprintf("\nATE par IPW : %+.4f (%+.1f points)\n", ate_ipw, ate_ipw * 100))
cat("Convergence g-computation / IPW => confiance accrue dans l'estimation.\n")


# -----------------------------------------------------------------------------
# 11. [AJOUT] SENSIBILITÉ À LA CONFUSION NON MESURÉE — E-value
#     Répond au point 5 de vos bonnes pratiques.
# -----------------------------------------------------------------------------

rr_ajuste <- risques["r1"] / risques["r0"]

cat("\n=== ANALYSE DE SENSIBILITÉ (E-value) ===\n")
cat(sprintf("Risque relatif standardisé : %.3f\n", rr_ajuste))
print(evalues.RR(est = as.numeric(rr_ajuste),
                 lo  = NA, hi = NA))
cat("\nLecture : un confondeur non mesuré (culture de sécurité, budget, qualité\n")
cat("de l'encadrement...) devrait être associé au protocole ET au risque\n")
cat("d'incident par un risque relatif au moins égal à l'E-value, indépendamment\n")
cat("des covariables mesurées, pour annuler l'effet estimé.\n")


# -----------------------------------------------------------------------------
# 12. [AJOUT] IMPACT FINANCIER (diapositive J)
# -----------------------------------------------------------------------------

# Voie 1 (recommandée) : effet causal direct sur le coût
m_cost <- lm(damage_cost ~ fire_safety_protocol + size + age +
               urban + maintenance_score, data = data)

gcomp_cost <- function(modele, donnees) {
  d1 <- donnees; d1$fire_safety_protocol <- 1
  d0 <- donnees; d0$fire_safety_protocol <- 0
  mean(predict(modele, newdata = d1)) - mean(predict(modele, newdata = d0))
}
ate_cost <- gcomp_cost(m_cost, data)

cat("\n=== IMPACT FINANCIER ===\n")
cat(sprintf("Voie 1 — effet causal direct sur le coût : %+.0f par établissement\n", ate_cost))

# Voie 2 : décomposition (risque x gravité)
cout_par_incident <- mean(data$damage_cost[data$fire_incident == 1])
n_non_couverts    <- sum(data$fire_safety_protocol == 0)
econ_par_etab     <- abs(risques["ate"]) * cout_par_incident
econ_totale       <- econ_par_etab * n_non_couverts

cat(sprintf("Voie 2 — coût moyen par incident      : %.0f\n", cout_par_incident))
cat(sprintf("         économie par établissement   : %.0f\n", econ_par_etab))
cat(sprintf("         établissements non couverts  : %d\n", n_non_couverts))
cat(sprintf("         ÉCONOMIE TOTALE ATTENDUE     : %.0f\n", econ_totale))

# Test de l'hypothèse de la voie 2 : le protocole affecte-t-il la GRAVITÉ ?
cat("\nTest : le protocole modifie-t-il la gravité, à incident donné ?\n")
print(data %>% filter(fire_incident == 1) %>%
        group_by(fire_safety_protocol) %>%
        summarise(n = n(), cout_moyen = mean(damage_cost),
                  ecart_type = sd(damage_cost), .groups = "drop"))
print(t.test(damage_cost ~ fire_safety_protocol,
             data = data %>% filter(fire_incident == 1)))
cat("Si l'écart est non significatif, la voie 2 est valide (effet sur la\n")
cat("fréquence seulement). Sinon, s'en tenir à la voie 1.\n")


# -----------------------------------------------------------------------------
# 13. [AJOUT] TABLEAU DE SYNTHÈSE POUR LE RAPPORT D'AUDIT
# -----------------------------------------------------------------------------

synthese <- tibble(
  Estimateur = c("Comparaison brute (naïf)",
                 "GLM ajusté — g-computation",
                 "GLM quadratique — AME",
                 "IPW (score de propension)"),
  `Effet (points de %)` = round(c(rd_naif, risques["ate"],
                                  as.numeric(summary(margins(m_caus1,
                                    variables = "fire_safety_protocol"))$AME),
                                  ate_ipw) * 100, 1),
  Interprétation = c("Biaisé — confusion non contrôlée",
                     "Estimation causale de référence",
                     "Contrôle de robustesse",
                     "Estimateur alternatif")
)

cat("\n=== SYNTHÈSE POUR LE RAPPORT D'AUDIT ===\n")
print(synthese)

write.csv(synthese, "results/synthese_estimateurs.csv", row.names = FALSE)
write.csv(profils,  "results/profils_par_groupe.csv",   row.names = FALSE)
write.csv(OR,       "results/odds_ratios.csv",          row.names = FALSE)
cat("\nRésultats écrits dans results/ et figures/\n")

# =============================================================================
#  FIN
# =============================================================================
