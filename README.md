# Portfolio

Le site est généré en HTML statique depuis les données structurées de `site/content.json` et les templates Jinja de `site/templates/`. Le template de base fournit la navigation, les métadonnées communes et le pied de page. Les projets, expériences, compétences et informations Anim’Est sont définis une fois dans `content.json`, puis réutilisés selon les besoins de chaque page.

Pour générer le site localement :

```sh
python3 -m pip install -r requirements-build.txt
python3 .github/scripts/build_site.py
python3 .github/scripts/validate_site.py dist
```

Le site généré est écrit dans `dist/`. GitHub Actions génère et vérifie cet artefact, puis le déploie sur GitHub Pages à chaque push sur `main`.
