/*
 * Formulaire de contact : envoi via FormSubmit (https://formsubmit.co),
 * service gratuit sans compte ni serveur. Remplace l'envoi Webflow.
 *
 * - Adresse de réception : attribut data-formsubmit du <form> dans contact.html.
 * - Le tout premier envoi déclenche un e-mail d'activation de FormSubmit à cette
 *   adresse : il faut cliquer sur le lien pour que les messages arrivent.
 * - Les blocs Webflow .w-form-done / .w-form-fail servent toujours de messages
 *   de succès et d'erreur.
 */
(function () {
  function init() {
    var forms = document.querySelectorAll('form[data-formsubmit]');
    Array.prototype.forEach.call(forms, function (form) {
      // Écoute en phase de capture pour passer avant le script Webflow.
      form.addEventListener('submit', function (e) {
        e.preventDefault();
        e.stopImmediatePropagation();
        send(form);
      }, true);
    });
  }

  function send(form) {
    var wrapper = form.parentNode;
    var done = wrapper.querySelector('.w-form-done');
    var fail = wrapper.querySelector('.w-form-fail');
    var button = form.querySelector('[type="submit"]');
    var label = button.value;

    // Honeypot anti-spam : un robot remplit ce champ caché, un humain non.
    var honey = form.querySelector('[name="_honey"]');
    if (honey && honey.value) return;

    var data = {
      'Nom et prénom': form.querySelector('[name="Contact-3-Name-2"]').value,
      'Email': form.querySelector('[name="Contact-3-Email-2"]').value,
      'Message': form.querySelector('[name="Contact-3-Message-2"]').value,
      _replyto: form.querySelector('[name="Contact-3-Email-2"]').value,
      _subject: 'Nouveau message depuis le site Aspar et Ducasse',
      _template: 'table'
    };

    button.value = button.getAttribute('data-wait') || label;
    button.disabled = true;
    if (fail) fail.style.display = 'none';

    fetch('https://formsubmit.co/ajax/' + form.getAttribute('data-formsubmit'), {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'Accept': 'application/json' },
      body: JSON.stringify(data)
    })
      .then(function (r) { return r.json().then(function (j) { return { ok: r.ok, body: j }; }); })
      .then(function (res) {
        if (!res.ok || String(res.body.success) !== 'true') throw new Error(res.body.message || 'Erreur');
        form.style.display = 'none';
        if (done) done.style.display = 'block';
      })
      .catch(function (err) {
        if (window.console) console.error('Formulaire de contact :', err);
        if (fail) fail.style.display = 'block';
      })
      .then(function () {
        button.value = label;
        button.disabled = false;
      });
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
