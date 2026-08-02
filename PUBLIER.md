# Publier ce dépôt sur GitHub

Le dépôt est déjà initialisé avec un premier commit sur la branche `main`.

## 1. Créer le dépôt distant

Sur https://github.com/new, créez un dépôt **vide** — sans README, sans .gitignore, sans licence, puisqu'ils sont déjà présents ici.

Nom suggéré : `audit-causal-risque-incendie`

Description suggérée :
> De la modélisation supervisée à l'estimation causale en audit interne — cas pratique du risque d'incendie hospitalier (R et Python).

Sujets (topics) à renseigner dans les paramètres du dépôt :
`causal-inference` · `audit` · `r` · `python` · `g-computation` · `propensity-score` · `potential-outcomes` · `statistics`

## 2. Pousser

```bash
cd audit-causal-risque-incendie
git remote add origin https://github.com/VOTRE-COMPTE/audit-causal-risque-incendie.git
git push -u origin main
```

Si vous utilisez SSH :

```bash
git remote add origin git@github.com:VOTRE-COMPTE/audit-causal-risque-incendie.git
git push -u origin main
```

## 3. Vérifier votre identité de commit

Le commit initial porte l'adresse `benmakrelouf@example.com`. Pour la remplacer par la vôtre **avant** de pousser :

```bash
git config user.email "votre.adresse@exemple.com"
git commit --amend --reset-author --no-edit
```

Sans cette correction, GitHub n'attribuera pas le commit à votre profil.

## 4. Après le premier push

- L'action GitHub (`.github/workflows/analyse.yml`) s'exécute automatiquement et rejoue toute l'analyse. Vérifiez qu'elle passe au vert dans l'onglet **Actions**.
- Dans **Settings → General**, activez les *Discussions* si vous souhaitez recueillir des retours.
- Le fichier `CITATION.cff` est reconnu par GitHub : un bouton « Cite this repository » apparaîtra automatiquement.

## 5. Pour aller plus loin

Un identifiant DOI via [Zenodo](https://zenodo.org) rend le dépôt citable dans un travail académique : connectez votre compte GitHub à Zenodo, activez le dépôt, puis créez une *release* — le DOI est généré à ce moment-là.
