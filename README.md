# portfolio

Site statique généré depuis les fragments de `site/pages/` avec le layout partagé de
`site/templates/base.html`. Les métadonnées et l’élément actif de navigation sont définis
dans `site/pages.json`. Le CSS, les scripts, les images et le PDF restent dans `site/`.

Pour générer le site localement, exécuter `python3 .github/scripts/build_site.py`.
Les pages complètes sont écrites dans `dist/`; GitHub Actions les valide puis les déploie
sur GitHub Pages à chaque push sur `main`.
