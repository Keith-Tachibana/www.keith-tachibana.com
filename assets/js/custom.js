/**
* Keith Tachibana's small additions to the Folio template.
* Loaded after assets/js/main.js.
*/
(function() {
  "use strict";

  /**
   * Keep the footer copyright year current
   */
  document.querySelectorAll('#copyright-year').forEach(el => {
    el.textContent = new Date().getFullYear();
  });

})();
