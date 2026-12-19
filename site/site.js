// theme toggle, mobile menu, copy buttons. The page works without this file.
(function () {
  var root = document.documentElement;
  var store = { get: function (k) { try { return localStorage.getItem(k); } catch (e) { return null; } },
                set: function (k, v) { try { localStorage.setItem(k, v); } catch (e) {} } };
  var theme = document.getElementById('theme');
  function sync() { if (theme) theme.setAttribute('aria-pressed', root.dataset.theme === 'light' ? 'true' : 'false'); }
  sync();
  if (theme) theme.addEventListener('click', function () {
    root.dataset.theme = root.dataset.theme === 'light' ? 'dark' : 'light';
    store.set('apptester-theme', root.dataset.theme); sync();
  });
  var burger = document.getElementById('burger'), nav = document.getElementById('primary-nav');
  if (burger && nav) {
    var set = function (open) { burger.setAttribute('aria-expanded', String(open)); nav.dataset.open = open ? 'true' : 'false'; };
    burger.addEventListener('click', function () { set(burger.getAttribute('aria-expanded') !== 'true'); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape') set(false); });
    nav.addEventListener('click', function (e) { if (e.target.closest('a')) set(false); });
  }
  document.querySelectorAll('[data-copy]').forEach(function (b) {
    b.addEventListener('click', function () {
      var done = function (ok) { var t = b.textContent; b.textContent = ok ? 'Copied' : 'Press Ctrl+C'; setTimeout(function () { b.textContent = t; }, 1600); };
      if (navigator.clipboard) navigator.clipboard.writeText(b.dataset.copy).then(function () { done(true); }, function () { done(false); });
      else done(false);
    });
  });
})();
