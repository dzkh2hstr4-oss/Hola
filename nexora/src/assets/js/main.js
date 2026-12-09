/* NEXORA AI — progressive enhancement. Site works without JS; this adds menus, tabs, filters, validation and animations. */
(function () {
  'use strict';
  var d = document;

  // Remember language choice (localStorage only, no cookies).
  d.querySelectorAll('[data-lang-switch]').forEach(function (a) {
    a.addEventListener('click', function () {
      try { localStorage.setItem('nexora-lang', a.getAttribute('data-lang-switch')); } catch (e) { /* private mode */ }
    });
  });
  try { localStorage.setItem('nexora-lang', d.documentElement.lang); } catch (e) { /* ignore */ }

  // Header shadow on scroll
  var header = d.querySelector('[data-header]');
  if (header) {
    var onScroll = function () { header.classList.toggle('scrolled', window.scrollY > 8); };
    window.addEventListener('scroll', onScroll, { passive: true });
    onScroll();
  }

  // Mobile menu
  var toggle = d.querySelector('[data-menu-toggle]');
  var nav = d.querySelector('[data-nav]');
  if (toggle && nav) {
    var setOpen = function (open) {
      nav.classList.toggle('open', open);
      toggle.setAttribute('aria-expanded', String(open));
      toggle.querySelector('.sr-only').textContent = toggle.getAttribute(open ? 'data-label-close' : 'data-label-open');
    };
    toggle.addEventListener('click', function () { setOpen(toggle.getAttribute('aria-expanded') !== 'true'); });
    d.addEventListener('keydown', function (e) { if (e.key === 'Escape' && nav.classList.contains('open')) { setOpen(false); toggle.focus(); } });
    nav.addEventListener('click', function (e) { if (e.target.closest('a')) setOpen(false); });
  }

  // Tabs (WAI-ARIA pattern with arrow keys)
  d.querySelectorAll('[data-tabs]').forEach(function (root) {
    var tabs = Array.prototype.slice.call(root.querySelectorAll('[role="tab"]'));
    var panels = tabs.map(function (t) { return d.getElementById(t.getAttribute('aria-controls')); });
    var select = function (i, focus) {
      tabs.forEach(function (t, j) {
        var on = i === j;
        t.setAttribute('aria-selected', String(on));
        t.tabIndex = on ? 0 : -1;
        panels[j].hidden = !on;
      });
      if (focus) tabs[i].focus();
    };
    tabs.forEach(function (t, i) {
      t.addEventListener('click', function () { select(i, false); });
      t.addEventListener('keydown', function (e) {
        var n = tabs.length, k = e.key, to = null;
        if (k === 'ArrowRight' || k === 'ArrowDown') to = (i + 1) % n;
        if (k === 'ArrowLeft' || k === 'ArrowUp') to = (i - 1 + n) % n;
        if (k === 'Home') to = 0;
        if (k === 'End') to = n - 1;
        if (to !== null) { e.preventDefault(); select(to, true); }
      });
    });
    select(0, false);
  });

  // Lead tracker demo filter
  d.querySelectorAll('.filters').forEach(function (group) {
    var table = group.parentElement.querySelector('[data-lead-table]');
    if (!table) return;
    group.addEventListener('click', function (e) {
      var btn = e.target.closest('[data-filter]');
      if (!btn) return;
      var f = btn.getAttribute('data-filter');
      group.querySelectorAll('[data-filter]').forEach(function (b) { b.setAttribute('aria-pressed', String(b === btn)); });
      table.querySelectorAll('tbody tr').forEach(function (r) { r.hidden = f !== '*' && r.getAttribute('data-status') !== f; });
    });
  });

  // Copy prompt
  d.querySelectorAll('[data-copy]').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var el = d.querySelector(btn.getAttribute('data-copy'));
      if (!el || !navigator.clipboard) return;
      navigator.clipboard.writeText(el.textContent).then(function () {
        var old = btn.textContent; btn.textContent = '✓'; setTimeout(function () { btn.textContent = old; }, 1500);
      });
    });
  });

  // Form validation (native constraints + accessible messages)
  d.querySelectorAll('form[data-validate]').forEach(function (form) {
    var err = form.querySelector('.form-error');
    form.addEventListener('submit', function (e) {
      var firstInvalid = null;
      form.querySelectorAll('[required]').forEach(function (el) {
        var ok = el.type === 'checkbox' ? el.checked : el.checkValidity() && el.value.trim() !== '';
        var target = el.type === 'checkbox' ? el.closest('.check') : el;
        target.classList.toggle('invalid', !ok);
        el.setAttribute('aria-invalid', String(!ok));
        if (!ok && !firstInvalid) firstInvalid = el;
      });
      if (firstInvalid) {
        e.preventDefault();
        if (err) err.hidden = false;
        firstInvalid.focus();
      } else if (err) {
        err.hidden = true;
      }
    });
  });

  // Reveal on scroll
  var items = d.querySelectorAll('.reveal');
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add('in'); io.unobserve(en.target); } });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });
    items.forEach(function (el) { io.observe(el); });
  } else {
    items.forEach(function (el) { el.classList.add('in'); });
  }
})();
