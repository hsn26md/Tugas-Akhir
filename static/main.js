// Skrip minimal untuk switch tema (gelap/terang) dan state loading tombol "Cari".
// Gerak jarum piringan dikendalikan murni oleh CSS (:has), bukan JavaScript.
(function () {
  var THEME_KEY = "lyricsearch-theme";
  var root = document.documentElement;

  function syncThemeButtons() {
    var isLight = root.getAttribute("data-theme") === "light";
    document.querySelectorAll("[data-theme-toggle]").forEach(function (button) {
      button.setAttribute("aria-pressed", isLight ? "true" : "false");
    });
  }

  function toggleTheme() {
    var nextIsLight = root.getAttribute("data-theme") !== "light";
    if (nextIsLight) {
      root.setAttribute("data-theme", "light");
    } else {
      root.removeAttribute("data-theme");
    }

    try {
      localStorage.setItem(THEME_KEY, nextIsLight ? "light" : "dark");
    } catch (e) {}

    syncThemeButtons();
  }

  document.querySelectorAll("[data-theme-toggle]").forEach(function (button) {
    button.addEventListener("click", toggleTheme);
  });
  syncThemeButtons();

  function setLoadingState(button, isLoading) {
    if (!button) {
      return;
    }

    if (isLoading) {
      button.disabled = true;
      button.innerHTML =
        '<span class="btn-eq" aria-hidden="true"><i></i><i></i><i></i></span>' +
        "<span>Mencari\u2026</span>";
    } else {
      button.disabled = false;
      button.textContent = "Cari";
    }
  }

  document.querySelectorAll("[data-search-form]").forEach(function (form) {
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

      setLoadingState(button, true);
    });
  });

  // Reset state tombol jika user kembali memakai tombol Back browser (bfcache)
  window.addEventListener("pageshow", function () {
    document.querySelectorAll("[data-search-button]").forEach(function (button) {
      setLoadingState(button, false);
    });
  });
})();
