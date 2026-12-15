# Site Laboratoire Aspar et Ducasse

Static copy of a Webflow site. Plain HTML/CSS/JS, no build step.

- Pages are the `*.html` files at the root; links between them are relative (`contact.html`).
- Main stylesheet: `css/labo-5426f1.webflow.shared.*.css` (Webflow class names, e.g. `.about-timeline_image`).
- `css/ajustements.css` is loaded after it on every page and holds our own size/spacing overrides: put new style tweaks there rather than editing the Webflow CSS.
- Interactions/animations are driven by Webflow IX2 in `js/webflow.*.js` using `data-w-id` attributes
  plus inline `<style>`/`style=""` initial states. Keep `data-w-id`, `data-wf-page`, `data-wf-site` attributes
  when editing markup, or animations break. Custom GSAP/Lenis/SplitType scripts are inline at the end of pages.
- Header, footer and nav are duplicated in every page: change them in all 7 files.
- Preview: `python3 -m http.server 8000`.
- Contact form posts to FormSubmit (AJAX) via `js/contact-form.js`; recipient is `data-formsubmit` on the form.
- Site content is in French.
