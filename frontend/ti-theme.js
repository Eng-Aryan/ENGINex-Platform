/* TI Platform — Unified Theme Engine v5
   Single source of truth. Works on ALL pages. */
(function () {
  var KEY = 'ti-theme';
  function saved() { return localStorage.getItem(KEY) || 'dark'; }

  function apply(theme) {
    var b = document.body;
    // body class
    if (theme === 'light') {
      b.classList.add('light'); b.classList.remove('dark');
    } else {
      b.classList.add('dark'); b.classList.remove('light');
    }
    // html attribute (for Bootstrap + data-theme pages)
    document.documentElement.setAttribute('data-theme', theme);
    document.documentElement.setAttribute('data-bs-theme', theme);

    // Update every theme icon on the page
    document.querySelectorAll(
      '#themeBtn i, #themeToggle i, #topbarThemeBtn i, #topbarThemeIcon, #themeIcon, .theme-toggle i, .theme-btn i, .theme-toggle-btn i'
    ).forEach(function(i) {
      if (theme === 'light') {
        i.className = i.className.replace(/bi-moon[\w-]*/g,'bi-sun-fill').replace(/fa-moon/g,'fa-sun');
      } else {
        i.className = i.className.replace(/bi-sun[\w-]*/g,'bi-moon-fill').replace(/fa-sun/g,'fa-moon');
      }
    });

    // Update every theme label span
    document.querySelectorAll(
      '#themeLabel, #themeText, #topbarThemeLabel, .theme-label'
    ).forEach(function(el) {
      el.textContent = theme === 'light' ? 'Light Mode' : 'Dark Mode';
    });

    // Update button spans that contain mode text
    document.querySelectorAll(
      '#themeBtn span, #themeToggle span, #topbarThemeBtn span, .theme-toggle span, .theme-btn span'
    ).forEach(function(s) {
      var t = s.textContent.toLowerCase();
      if (t.includes('mode') || t.includes('light') || t.includes('dark')) {
        s.textContent = theme === 'light' ? ' Light Mode' : ' Dark Mode';
      }
    });
  }

  // Apply immediately to prevent flash
  apply(saved());

  window.TI_toggleTheme = function () {
    var next = saved() === 'dark' ? 'light' : 'dark';
    localStorage.setItem(KEY, next);
    apply(next);
  };

  window.TI_getTheme = function () { return saved(); };

  document.addEventListener('DOMContentLoaded', function () {
    apply(saved());
    // Hook ALL theme buttons (remove old listeners by cloning)
    document.querySelectorAll(
      '#themeBtn, #themeToggle, #topbarThemeBtn, .theme-toggle, .theme-btn, .theme-toggle-btn, [data-theme-toggle]'
    ).forEach(function (btn) {
      var clone = btn.cloneNode(true);
      btn.parentNode.replaceChild(clone, btn);
      clone.addEventListener('click', window.TI_toggleTheme);
    });
  });
})();
