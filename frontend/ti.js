/* ENGINex — Theme Engine v3 (FIXED)
   Loaded with defer — DOM is always ready when this runs. */
(function(){
  var K = 'ti-theme';
  function get(){ return localStorage.getItem(K) || 'dark'; }

  function apply(t){
    var L = (t === 'light');

    /* Body classes */
    document.body.classList.toggle('light', L);
    document.body.classList.toggle('dark', !L);

    /* html attribute */
    document.documentElement.setAttribute('data-theme', t);

    /* Every moon/sun icon in sidebar theme btn and topbar */
    document.querySelectorAll(
      '.sb-theme-btn i, .tb-theme-btn i, #topbarThemeIcon, .ti-icon'
    ).forEach(function(el){
      var c = (el.className || '').replace(/bi-(?:sun|moon)[\w-]*/g, '').trim();
      el.className = c + (L ? ' bi-sun-fill' : ' bi-moon-fill');
    });

    /* Every label span */
    document.querySelectorAll(
      '.sb-theme-btn span, .tb-theme-btn span, #topbarThemeLabel, .ti-label'
    ).forEach(function(el){
      el.textContent = L ? ' Light Mode' : ' Dark Mode';
    });

    /* Topbar button border/color */
    var tb = document.getElementById('topbarThemeBtn');
    if(tb){
      tb.style.borderColor = L ? '#c8d8ee' : '#334155';
      tb.style.color       = L ? '#0d1829' : '#e2e8f0';
    }
  }

  window.TI_toggleTheme = function(){
    var n = get() === 'dark' ? 'light' : 'dark';
    localStorage.setItem(K, n);
    apply(n);
  };
  window.TI_getTheme = get;

  /* Apply once DOM is ready (guaranteed because script has defer) */
  apply(get());
})();
