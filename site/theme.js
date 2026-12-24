/* Dark and light themes. The first visit follows the system setting; a choice made with the
   theme button is remembered in this browser only (localStorage "tapnaut-theme", never sent
   anywhere). Loaded in <head> so the page is drawn in the right theme from the start. */
(function () {
  var KEY = 'tapnaut-theme', root = document.documentElement;
  var light = window.matchMedia ? matchMedia('(prefers-color-scheme: light)') : null;
  function saved() { try { return localStorage.getItem(KEY); } catch (e) { return null; } }
  function system() { return light && light.matches ? 'light' : 'dark'; }
  function apply(t) {
    root.setAttribute('data-theme', t);
    var meta = document.querySelector('meta[name="theme-color"]');
    if (meta) meta.setAttribute('content', t === 'light' ? '#f6f7fc' : '#0b1020');
    var buttons = document.querySelectorAll('.theme');
    for (var i = 0; i < buttons.length; i++) {
      buttons[i].setAttribute('aria-label', t === 'light' ? 'Switch to dark theme' : 'Switch to light theme');
      buttons[i].title = buttons[i].getAttribute('aria-label');
    }
  }
  var s = saved();
  apply(s === 'light' || s === 'dark' ? s : system());
  if (light && light.addEventListener) light.addEventListener('change', function () { if (!saved()) apply(system()); });
  document.addEventListener('DOMContentLoaded', function () {
    apply(root.getAttribute('data-theme'));
    var buttons = document.querySelectorAll('.theme');
    for (var i = 0; i < buttons.length; i++) buttons[i].addEventListener('click', function () {
      var t = root.getAttribute('data-theme') === 'light' ? 'dark' : 'light';
      try { localStorage.setItem(KEY, t); } catch (e) {}
      apply(t);
    });
  });
})();
