/**
 * TI Platform — Universal Theme Engine
 * One file. One key. Works on ALL 11 pages.
 */
(function () {
  var KEY = 'ti-theme';

  function getSaved() {
    return localStorage.getItem(KEY) || 'dark';
  }

  function applyTheme(theme) {
    var isLight = (theme === 'light');

    /* 1. body class */
    document.body.classList.toggle('light', isLight);
    document.body.classList.toggle('dark',  !isLight);

    /* 2. Every moon/sun icon */
    document.querySelectorAll('#topbarThemeIcon, #themeIcon, .ti-theme-icon').forEach(function(el){
      var cls = el.className || '';
      cls = cls.replace(/bi-(?:sun|moon)[\w-]*/g, '');
      el.className = (cls + (isLight ? ' bi-sun-fill' : ' bi-moon-fill')).trim();
    });

    /* 3. Every label span */
    document.querySelectorAll('#topbarThemeLabel, #themeLabel, .ti-theme-label').forEach(function(el){
      el.textContent = isLight ? ' Light Mode' : ' Dark Mode';
    });

    /* 4. Sidebar #themeBtn (index.html) */
    var sb = document.getElementById('themeBtn');
    if (sb) {
      var i = sb.querySelector('i');
      var s = sb.querySelector('span');
      if (i) i.className = isLight ? 'bi bi-sun-fill' : 'bi bi-moon';
      if (s) s.textContent = isLight ? ' Light Mode' : ' Dark Mode';
    }

    /* 5. Topbar button colour */
    var tb = document.getElementById('topbarThemeBtn');
    if (tb) {
      tb.style.borderColor = isLight ? '#cbd5e1' : '#334155';
      tb.style.color       = isLight ? '#1e293b' : '#e2e8f0';
    }
  }

  window.TI_toggleTheme = function () {
    var next = getSaved() === 'dark' ? 'light' : 'dark';
    localStorage.setItem(KEY, next);
    applyTheme(next);
  };

  window.TI_getTheme = getSaved;

  /* Apply before first paint (no flash) */
  applyTheme(getSaved());

  /* Apply again once DOM is ready (buttons exist now) */
  document.addEventListener('DOMContentLoaded', function () {
    applyTheme(getSaved());
  });
})();
