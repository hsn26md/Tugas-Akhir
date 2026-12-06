// Skrip minimal untuk state loading tombol "Cari" saat form disubmit.
(function () {
  var forms = document.querySelectorAll("[data-search-form]");

  forms.forEach(function (form) {
    var input = form.querySelector(".search-input");
    var button = form.querySelector("[data-search-button]");

    form.addEventListener("submit", function (event) {
      if (!input) {
        return;
      }

      // Jika hanya spasi, jangan submit; arahkan fokus kembali ke kotak cari
      if (!input.value.trim()) {
        event.preventDefault();
        input.focus();
        return;
      }

      if (button) {
        button.disabled = true;
        button.textContent = "Mencari\u2026";
      }
    });
  });

  // Reset state tombol jika user menekan tombol Back di browser (bfcache)
  window.addEventListener("pageshow", function () {
    document.querySelectorAll("[data-search-button]").forEach(function (button) {
      button.disabled = false;
      button.textContent = "Cari";
    });
  });
})();
