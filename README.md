# Laboratoire Aspar et Ducasse — site web

Copie exacte du site Webflow (labo-5426f1.webflow.io) en HTML/CSS/JS statique.
Tous les fichiers (images, polices, scripts, styles) sont dans ce dépôt :
le site ne dépend plus de Webflow.

## Voir le site en local

Ouvrir `index.html` dans le navigateur fonctionne, mais certains effets
(animations Lottie des icônes) ont besoin d'un petit serveur :

```bash
python3 -m http.server 8000
# puis ouvrir http://localhost:8000
```

## Organisation

| Dossier / fichier | Contenu |
|---|---|
| `*.html` | Les 7 pages (`index.html` = accueil) |
| `css/` | Styles Webflow (`labo-5426f1.webflow.shared.*.css`), police Outfit (`fonts.css`) |
| `js/` | Scripts Webflow (animations, menu, formulaires) |
| `js/vendor/` | Bibliothèques externes : jQuery, GSAP, ScrollTrigger, Lenis, SplitType, WebFont |
| `images/` | Images et icônes |
| `fonts/` | Fichiers de la police Outfit |
| `documents/` | Animations Lottie (icônes Instagram/Facebook) |
| `outils/aspirer-webflow.py` | Script qui a servi à faire la copie (pour refaire une copie depuis Webflow) |

## Mettre en ligne

C'est un site statique : il peut être hébergé tel quel sur Netlify, Vercel,
Cloudflare Pages, GitHub Pages ou n'importe quel hébergeur web.

## Points à savoir

- **Formulaire de contact** (`contact.html`) : sur Webflow, l'envoi passait par
  les serveurs de Webflow. Hors de Webflow il faut le brancher sur un autre
  service (Formspree, Netlify Forms, etc.).
- **Adobe Fonts (Typekit)** : le code Webflow charge un kit Adobe
  (`vqw1kwc`) qui n'est utilisé par aucun style ; il peut être retiré.
- Les pages `savoir-faire-copy` et `travaux-copy` gardent leurs noms Webflow.
