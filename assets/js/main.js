(function () {
  'use strict';

  var root = document.documentElement;

  function $(selector, scope) {
    return (scope || document).querySelector(selector);
  }

  function $$(selector, scope) {
    return Array.prototype.slice.call((scope || document).querySelectorAll(selector));
  }

  /* ------------------------------------------------------------------------
     Site data (injected by build.py)
     ------------------------------------------------------------------------ */
  var DATA = {};
  var dataEl = document.getElementById('site-data');
  if (dataEl) {
    try { DATA = JSON.parse(dataEl.textContent || '{}'); } catch (err) { DATA = {}; }
  }
  var TERM = DATA.terminal || {};
  var PROJECT_COUNTS = DATA.projectCounts || { many: '{n} projects shown', one: '1 project shown' };

  var storage = {
    get: function (key) {
      try { return window.localStorage.getItem(key); } catch (err) { return null; }
    },
    set: function (key, value) {
      try { window.localStorage.setItem(key, value); } catch (err) { /* storage unavailable */ }
    }
  };

  function media(query) {
    return window.matchMedia ? window.matchMedia(query) : null;
  }
  function onMediaChange(query, handler) {
    if (!query) return;
    if (typeof query.addEventListener === 'function') query.addEventListener('change', handler);
    else if (typeof query.addListener === 'function') query.addListener(handler);
  }

  var lightQuery = media('(prefers-color-scheme: light)');
  var reduceQuery = media('(prefers-reduced-motion: reduce)');
  var narrowQuery = media('(max-width: 1200px)');

  /* ------------------------------------------------------------------------
     Theme: auto / dark / light, stored in localStorage
     ------------------------------------------------------------------------ */
  var THEME_PREFS = ['auto', 'dark', 'light'];
  var themeSelect = $('[data-theme-select]');
  var themeMeta = $('meta[name="theme-color"]');
  var themeColors = DATA.themeColors || { dark: '#081018', light: '#f4f0e6' };
  var themePref = storage.get('anas-theme');
  if (THEME_PREFS.indexOf(themePref) === -1) themePref = root.getAttribute('data-theme-pref') || 'auto';
  if (THEME_PREFS.indexOf(themePref) === -1) themePref = 'auto';

  function resolveTheme(pref) {
    if (pref === 'light' || pref === 'dark') return pref;
    return lightQuery && lightQuery.matches ? 'light' : 'dark';
  }

  function applyTheme(pref, persist) {
    if (THEME_PREFS.indexOf(pref) === -1) pref = 'auto';
    themePref = pref;
    var theme = resolveTheme(pref);
    root.setAttribute('data-theme', theme);
    root.setAttribute('data-theme-pref', pref);
    root.style.colorScheme = theme;
    if (themeSelect && themeSelect.value !== pref) themeSelect.value = pref;
    if (themeMeta) themeMeta.setAttribute('content', themeColors[theme] || themeColors.dark || '#081018');
    if (persist !== false) storage.set('anas-theme', pref);
  }

  applyTheme(themePref, false);
  if (themeSelect) {
    themeSelect.addEventListener('change', function () {
      applyTheme(themeSelect.value, true);
    });
  }
  onMediaChange(lightQuery, function () {
    if (themePref === 'auto') applyTheme('auto', false);
  });

  /* ------------------------------------------------------------------------
     Motion preference, scroll reveal and troubleshooting-step animation
     ------------------------------------------------------------------------ */
  var MOTION_PREFS = ['system', 'reduce'];
  var motionSelect = $('[data-motion-select]');
  var motionPref = storage.get('anas-motion');
  if (MOTION_PREFS.indexOf(motionPref) === -1) motionPref = 'system';
  if (motionSelect) motionSelect.value = motionPref;

  function prefersReducedMotion() {
    return motionPref === 'reduce' || !!(reduceQuery && reduceQuery.matches);
  }

  var revealItems = $$('[data-reveal]');
  var revealObserver = null;

  function revealAll() {
    revealItems.forEach(function (el) { el.classList.add('in-view'); });
    if (revealObserver) {
      revealObserver.disconnect();
      revealObserver = null;
    }
  }

  function syncReveal() {
    if (!revealItems.length) return;
    if (prefersReducedMotion() || !('IntersectionObserver' in window)) {
      revealAll();
      return;
    }
    var pending = revealItems.filter(function (el) { return !el.classList.contains('in-view'); });
    if (!pending.length) return;
    if (!revealObserver) {
      revealObserver = new IntersectionObserver(function (entries, observer) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) {
            entry.target.classList.add('in-view');
            observer.unobserve(entry.target);
          }
        });
      }, { rootMargin: '0px 0px -7% 0px', threshold: 0.06 });
    }
    pending.forEach(function (el) { revealObserver.observe(el); });
  }

  var consoleEl = $('[data-console]');
  var stepsContainer = $('[data-steps]');
  var steps = stepsContainer
    ? Array.prototype.slice.call(stepsContainer.children).filter(function (el) { return el.tagName === 'LI'; })
    : [];
  var STEP_INTERVAL = 2800;
  var stepIndex = -1;
  var stepTimer = null;
  var consoleVisible = false;

  function stopSteps() {
    if (stepTimer !== null) {
      window.clearInterval(stepTimer);
      stepTimer = null;
    }
  }

  function showStep(index) {
    stepIndex = index;
    steps.forEach(function (li, i) { li.classList.toggle('is-active', i === index); });
  }

  function startSteps() {
    stopSteps();
    if (!steps.length || prefersReducedMotion() || !consoleVisible) return;
    steps.forEach(function (li) { li.classList.remove('is-static'); });
    if (stepIndex < 0 || stepIndex >= steps.length) stepIndex = 0;
    showStep(stepIndex);
    stepTimer = window.setInterval(function () {
      showStep((stepIndex + 1) % steps.length);
    }, STEP_INTERVAL);
  }

  function setStepsStatic() {
    stopSteps();
    steps.forEach(function (li) {
      li.classList.remove('is-active');
      li.classList.add('is-static');
    });
    stepIndex = -1;
  }

  function syncSteps() {
    if (!steps.length) return;
    if (prefersReducedMotion()) {
      setStepsStatic();
      return;
    }
    steps.forEach(function (li) { li.classList.remove('is-static'); });
    if (consoleVisible) {
      startSteps();
    } else {
      stopSteps();
      steps.forEach(function (li) { li.classList.remove('is-active'); });
      stepIndex = -1;
    }
  }

  if (steps.length && consoleEl && 'IntersectionObserver' in window) {
    var consoleObserver = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.target !== consoleEl) return;
        consoleVisible = entry.isIntersecting;
        if (consoleVisible) startSteps();
        else syncSteps();
      });
    }, { threshold: 0.2 });
    consoleObserver.observe(consoleEl);
  } else if (steps.length) {
    consoleVisible = true;
  }

  function applyMotion(pref, persist) {
    if (MOTION_PREFS.indexOf(pref) === -1) pref = 'system';
    motionPref = pref;
    if (persist !== false) storage.set('anas-motion', pref);
    if (motionSelect && motionSelect.value !== pref) motionSelect.value = pref;
    if (pref === 'reduce') root.setAttribute('data-motion', 'reduce');
    else root.removeAttribute('data-motion');
    syncReveal();
    syncSteps();
  }

  applyMotion(motionPref, false);
  if (motionSelect) {
    motionSelect.addEventListener('change', function () {
      applyMotion(motionSelect.value, true);
    });
  }
  onMediaChange(reduceQuery, function () {
    syncReveal();
    syncSteps();
  });

  /* ------------------------------------------------------------------------
     Header, scroll progress, back-to-top and active navigation
     ------------------------------------------------------------------------ */
  var header = $('.site-header');
  var progressBar = $('#scroll-progress');
  var toTop = $('[data-to-top]');
  var navLinks = $$('[data-nav-link]');
  var navSections = navLinks.map(function (link) {
    var href = link.getAttribute('href') || '';
    return { link: link, el: href.charAt(0) === '#' ? document.getElementById(href.slice(1)) : null };
  }).filter(function (item) { return !!item.el; });
  var activeSectionId = '';
  var scrollTicking = false;

  function updateActiveNav() {
    if (!navSections.length) return;
    var offset = (header ? header.offsetHeight : 0) + 110;
    var current = '';
    navSections.forEach(function (item) {
      var rect = item.el.getBoundingClientRect();
      if (rect.top <= offset && rect.bottom > offset) current = item.el.id;
    });
    var doc = document.documentElement;
    if (window.innerHeight + (window.scrollY || 0) >= (doc.scrollHeight || 0) - 4) {
      current = navSections[navSections.length - 1].el.id;
    }
    if (current === activeSectionId) return;
    activeSectionId = current;
    navSections.forEach(function (item) {
      var isActive = item.el.id === current;
      item.link.classList.toggle('is-active', isActive);
      if (isActive) item.link.setAttribute('aria-current', 'location');
      else item.link.removeAttribute('aria-current');
    });
  }

  function updateScrollUI() {
    scrollTicking = false;
    var doc = document.documentElement;
    var scrollTop = window.scrollY || doc.scrollTop || 0;
    var max = Math.max(1, (doc.scrollHeight || 0) - window.innerHeight);
    var ratio = Math.min(1, Math.max(0, scrollTop / max));

    if (progressBar) progressBar.style.transform = 'scaleX(' + ratio.toFixed(4) + ')';
    if (header) header.classList.toggle('is-scrolled', scrollTop > 8);
    if (toTop) toTop.classList.toggle('is-visible', scrollTop > 520);
    updateActiveNav();
  }

  function requestScrollUpdate() {
    if (scrollTicking) return;
    scrollTicking = true;
    window.requestAnimationFrame(updateScrollUI);
  }

  window.addEventListener('scroll', requestScrollUpdate, { passive: true });
  window.addEventListener('resize', requestScrollUpdate);
  window.addEventListener('load', requestScrollUpdate);
  if (document.fonts && document.fonts.ready && typeof document.fonts.ready.then === 'function') {
    document.fonts.ready.then(requestScrollUpdate);
  }
  updateScrollUI();

  if (toTop) {
    toTop.addEventListener('click', function () {
      window.scrollTo({ top: 0, behavior: prefersReducedMotion() ? 'auto' : 'smooth' });
      var brand = $('.site-header .logo');
      if (brand) {
        try { brand.focus({ preventScroll: true }); } catch (err) { brand.focus(); }
      }
    });
  }

  /* ------------------------------------------------------------------------
     Mobile menu
     ------------------------------------------------------------------------ */
  var menuToggle = $('[data-menu-toggle]');
  var mobilePanel = $('[data-mobile-panel]');
  var mobileLinks = $$('[data-mobile-link]');
  var menuOpen = false;

  function setMenu(open, focusToggle) {
    if (!menuToggle || !mobilePanel) return;
    menuOpen = open;
    menuToggle.setAttribute('aria-expanded', open ? 'true' : 'false');
    if (open) {
      mobilePanel.setAttribute('data-open', 'true');
      menuToggle.setAttribute('aria-label', menuToggle.getAttribute('data-label-close') || 'Close menu');
      if (mobileLinks[0]) {
        try { mobileLinks[0].focus({ preventScroll: true }); } catch (err) { mobileLinks[0].focus(); }
      }
    } else {
      mobilePanel.removeAttribute('data-open');
      menuToggle.setAttribute('aria-label', menuToggle.getAttribute('data-label-open') || 'Open menu');
      if (focusToggle) {
        try { menuToggle.focus({ preventScroll: true }); } catch (err) { menuToggle.focus(); }
      }
    }
  }

  if (menuToggle && mobilePanel) {
    menuToggle.addEventListener('click', function () { setMenu(!menuOpen, !menuOpen); });

    document.addEventListener('click', function (event) {
      if (!menuOpen) return;
      var target = event.target;
      if (mobilePanel.contains(target) || menuToggle.contains(target)) return;
      setMenu(false, false);
    });

    document.addEventListener('keydown', function (event) {
      if (event.key === 'Escape' && menuOpen) {
        event.preventDefault();
        setMenu(false, true);
      }
    });

    mobileLinks.forEach(function (link) {
      link.addEventListener('click', function () { setMenu(false, false); });
    });

    onMediaChange(narrowQuery, function (event) {
      if (!event.matches && menuOpen) setMenu(false, false);
    });
  }

  /* ------------------------------------------------------------------------
     Copy email (Clipboard API + legacy fallback)
     ------------------------------------------------------------------------ */
  function legacyCopy(text) {
    var area = document.createElement('textarea');
    area.value = text;
    area.setAttribute('readonly', '');
    area.style.position = 'fixed';
    area.style.top = '0';
    area.style.left = '-9999px';
    area.style.opacity = '0';
    document.body.appendChild(area);

    var selection = window.getSelection ? window.getSelection() : null;
    var savedRange = selection && selection.rangeCount > 0 ? selection.getRangeAt(0) : null;
    var ok = false;
    try {
      area.focus();
      area.select();
      area.setSelectionRange(0, area.value.length);
      ok = document.execCommand('copy');
    } catch (err) {
      ok = false;
    }
    if (area.parentNode) area.parentNode.removeChild(area);
    if (savedRange && selection) {
      try {
        selection.removeAllRanges();
        selection.addRange(savedRange);
      } catch (err) { /* ignore */ }
    }
    return ok;
  }

  function copyText(text) {
    if (navigator.clipboard && window.isSecureContext) {
      return navigator.clipboard.writeText(text).then(function () { return true; }, function () {
        return legacyCopy(text);
      });
    }
    return Promise.resolve(legacyCopy(text));
  }

  var copyStatus = $('#copy-status');
  $$('[data-copy]').forEach(function (button) {
    var resetTimer = null;
    button.addEventListener('click', function () {
      var text = button.getAttribute('data-copy') || '';
      var label = $('[data-copy-label]', button);
      if (label && button.getAttribute('data-copy-default') === null) {
        button.setAttribute('data-copy-default', label.textContent || '');
      }
      copyText(text).then(function (ok) {
        var message = ok ? (button.getAttribute('data-copied') || '') : (button.getAttribute('data-copy-error') || '');
        button.classList.toggle('is-copied', ok);
        button.classList.toggle('is-error', !ok);
        if (label) {
          label.textContent = ok ? (button.getAttribute('data-copied') || '') : (button.getAttribute('data-copy-default') || '');
        }
        if (copyStatus) copyStatus.textContent = message;
        if (resetTimer) window.clearTimeout(resetTimer);
        resetTimer = window.setTimeout(function () {
          button.classList.remove('is-copied');
          button.classList.remove('is-error');
          if (label) label.textContent = button.getAttribute('data-copy-default') || '';
          if (copyStatus) copyStatus.textContent = '';
        }, 3200);
      });
    });
  });

  /* ------------------------------------------------------------------------
     Project filters and live count
     ------------------------------------------------------------------------ */
  var projectsRoot = $('[data-projects]');
  var filterBar = $('[data-filters]');
  var filterButtons = $$('.filter-btn[data-filter]');
  var projectCards = projectsRoot ? $$('.project-card[data-category]', projectsRoot) : [];
  var projectCount = $('#project-count');

  function formatProjectCount(count) {
    var template = count === 1 ? PROJECT_COUNTS.one : PROJECT_COUNTS.many;
    return String(template || '{n}').replace('{n}', String(count));
  }

  function applyFilter(filter) {
    if (!filterButtons.length) return;
    var exists = filterButtons.some(function (btn) { return btn.getAttribute('data-filter') === filter; });
    if (!exists) filter = 'all';
    var visible = 0;

    filterButtons.forEach(function (btn) {
      btn.setAttribute('aria-pressed', btn.getAttribute('data-filter') === filter ? 'true' : 'false');
    });

    projectCards.forEach(function (card) {
      var matches = filter === 'all' || card.getAttribute('data-category') === filter;
      card.hidden = !matches;
      if (matches) {
        visible += 1;
        if (card.hasAttribute('data-reveal')) {
          if (!card.classList.contains('in-view')) card.classList.add('in-view');
          if (revealObserver) revealObserver.unobserve(card);
        }
      }
    });

    if (projectCount) projectCount.textContent = formatProjectCount(visible);
  }

  if (filterBar && filterButtons.length) {
    filterBar.hidden = false;
    filterButtons.forEach(function (btn) {
      btn.addEventListener('click', function () {
        applyFilter(btn.getAttribute('data-filter') || 'all');
      });
    });
    applyFilter('all');
  }

  /* ------------------------------------------------------------------------
     Print: expand every <details> while printing, then restore
     ------------------------------------------------------------------------ */
  var printOpenedDetails = [];
  function openDetailsForPrint() {
    $$('details').forEach(function (details) {
      if (!details.open) {
        details.open = true;
        printOpenedDetails.push(details);
      }
    });
  }
  function restoreDetailsAfterPrint() {
    printOpenedDetails.forEach(function (details) {
      if (details.isConnected !== false) details.open = false;
    });
    printOpenedDetails = [];
  }
  window.addEventListener('beforeprint', openDetailsForPrint);
  window.addEventListener('afterprint', restoreDetailsAfterPrint);
  onMediaChange(media('print'), function (event) {
    if (event.matches) openDetailsForPrint();
    else restoreDetailsAfterPrint();
  });

  /* ------------------------------------------------------------------------
     Terminal overlay
     ------------------------------------------------------------------------ */
  var termDialog = $('#terminal');
  var termForm = $('#terminal-form');
  var termInput = $('#terminal-input');
  var termOutput = $('#terminal-output');
  var termCloseBtn = $('[data-terminal-close]');
  var termOpeners = $$('[data-terminal-open]');

  if (termDialog && termForm && termInput && termOutput) {
    var commandHistory = [];
    var historyIndex = 0;
    var lastTrigger = null;
    var pendingClose = null;
    var isOpen = false;
    var modalOpen = false;
    var closing = false;
    var closingTimer = null;
    var welcomeShown = false;

    var defaultCommands = ['help', 'whoami', 'status', 'skills', 'projects', 'open', 'contact', 'cv', 'letter', 'theme', 'lang', 'clear', 'exit'];
    var commands = defaultCommands.slice();
    if (Array.isArray(TERM.help)) {
      TERM.help.forEach(function (row) {
        var name = String(row && row[0] || '').trim().split(/\s+/)[0].toLowerCase();
        if (name && commands.indexOf(name) === -1) commands.push(name);
      });
    }
    var ARG_COMPLETIONS = {
      open: ['1', '2', '3', '4'],
      theme: ['dark', 'light', 'auto'],
      lang: ['fr', 'en', 'ar']
    };

    function scrollTerminal() {
      termOutput.scrollTop = termOutput.scrollHeight;
    }

    function termLine(text, modifier) {
      var p = document.createElement('p');
      p.className = 't-line' + (modifier ? ' t-line--' + modifier : '');
      p.textContent = text;
      return p;
    }

    function appendLine(text, modifier) {
      termOutput.appendChild(termLine(String(text), modifier));
      scrollTerminal();
    }

    function appendBlock(text, modifier) {
      String(text || '').split('\n').forEach(function (line) { appendLine(line, modifier); });
    }

    function appendEcho(raw) {
      var p = document.createElement('p');
      p.className = 't-line t-line--cmd';
      var prompt = document.createElement('span');
      prompt.className = 't-prompt';
      prompt.textContent = 'anas@portfolio:~$ ';
      p.appendChild(prompt);
      p.appendChild(document.createTextNode(raw));
      termOutput.appendChild(p);
      scrollTerminal();
    }

    function ensureWelcome() {
      if (welcomeShown) return;
      welcomeShown = true;
      var lines = Array.isArray(TERM.welcome) ? TERM.welcome : [];
      lines.forEach(function (line, i) { appendLine(line, i === 0 ? '' : 'muted'); });
    }

    function renderHelp() {
      var rows = Array.isArray(TERM.help) ? TERM.help : [];
      var wrap = document.createElement('div');
      wrap.className = 't-help';
      rows.forEach(function (row) {
        var line = document.createElement('div');
        line.className = 't-help-row';
        var code = document.createElement('code');
        code.textContent = String(row && row[0] || '');
        var desc = document.createElement('span');
        desc.textContent = String(row && row[1] || '');
        line.appendChild(code);
        line.appendChild(desc);
        wrap.appendChild(line);
      });
      termOutput.appendChild(wrap);
      scrollTerminal();
    }

    function isVisible(el) {
      if (!el || el.isConnected === false || el.hidden) return false;
      return !!(el.offsetWidth || el.offsetHeight || el.getClientRects().length);
    }

    function focusAfterClose(target) {
      var el = isVisible(target) ? target : null;
      if (!el && isVisible(lastTrigger)) el = lastTrigger;
      if (!el && menuToggle && isVisible(menuToggle)) el = menuToggle;
      if (!el) {
        for (var i = 0; i < termOpeners.length; i += 1) {
          if (isVisible(termOpeners[i])) { el = termOpeners[i]; break; }
        }
      }
      lastTrigger = null;
      if (el) {
        try { el.focus({ preventScroll: true }); } catch (err) { el.focus(); }
      }
    }

    function finishClose() {
      if (!isOpen) return;
      isOpen = false;
      root.classList.remove('terminal-open');
      var plan = pendingClose;
      pendingClose = null;
      if (plan && typeof plan.after === 'function') {
        try { plan.after(); } catch (err) { /* ignore */ }
      }
      focusAfterClose(plan ? plan.focus : null);
      termInput.value = '';
      closing = false;
      if (closingTimer !== null) {
        window.clearTimeout(closingTimer);
        closingTimer = null;
      }
    }

    function requestClose(plan) {
      if (!isOpen) return;
      pendingClose = plan || null;
      if (modalOpen) {
        try {
          termDialog.close();
        } catch (err) {
          modalOpen = false;
          termDialog.removeAttribute('open');
          finishClose();
        }
      } else {
        termDialog.removeAttribute('open');
        finishClose();
      }
    }

    function openTerminal(trigger) {
      if (isOpen) {
        termInput.focus();
        return;
      }
      lastTrigger = trigger || document.activeElement;
      if (menuOpen) setMenu(false, false);
      ensureWelcome();
      isOpen = true;
      closing = false;
      root.classList.add('terminal-open');

      if (typeof termDialog.showModal === 'function') {
        if (!termDialog.open) {
          try {
            termDialog.showModal();
            modalOpen = true;
          } catch (err) {
            modalOpen = false;
            termDialog.setAttribute('open', '');
          }
        } else {
          modalOpen = true;
        }
      } else {
        modalOpen = false;
        termDialog.setAttribute('open', '');
      }

      try { termInput.focus({ preventScroll: true }); } catch (err) { termInput.focus(); }
      scrollTerminal();
    }

    termOpeners.forEach(function (btn) {
      btn.addEventListener('click', function () { openTerminal(btn); });
    });

    if (termCloseBtn) termCloseBtn.addEventListener('click', function () { requestClose(null); });

    termDialog.addEventListener('close', finishClose);
    termDialog.addEventListener('cancel', function () {
      pendingClose = null;
    });
    termDialog.addEventListener('click', function (event) {
      if (event.target === termDialog) requestClose(null);
    });
    termDialog.addEventListener('keydown', function (event) {
      if (event.key === 'Escape' && !modalOpen) {
        event.preventDefault();
        requestClose(null);
      }
    });

    function completeInput() {
      var value = termInput.value;
      if (!value.trim()) return;
      var trailingSpace = /\s$/.test(value);
      var parts = value.trim().split(/\s+/);

      function commonPrefix(values) {
        var prefix = values[0] || '';
        values.slice(1).forEach(function (item) {
          var i = 0;
          while (i < prefix.length && i < item.length && prefix.charAt(i) === item.charAt(i)) i += 1;
          prefix = prefix.slice(0, i);
        });
        return prefix;
      }

      if (parts.length === 1 && !trailingSpace) {
        var cmdPrefix = parts[0].toLowerCase();
        var cmdMatches = commands.filter(function (cmd) { return cmd.indexOf(cmdPrefix) === 0; });
        var cmdFill = '';
        if (cmdMatches.length === 1) cmdFill = cmdMatches[0] + ' ';
        else if (cmdMatches.length > 1) cmdFill = commonPrefix(cmdMatches);
        if (cmdFill && cmdFill.length > parts[0].length) termInput.value = cmdFill;
        return;
      }

      var command = (parts[0] || '').toLowerCase();
      var allowed = ARG_COMPLETIONS[command];
      if (!allowed) return;
      var argPrefix = trailingSpace ? '' : (parts[1] || '').toLowerCase();
      var argMatches = allowed.filter(function (item) { return item.indexOf(argPrefix) === 0; });
      var argFill = '';
      if (argMatches.length === 1) argFill = argMatches[0] + ' ';
      else if (argMatches.length > 1) {
        var prefix = commonPrefix(argMatches);
        if (prefix.length > argPrefix.length) argFill = prefix;
      }
      if (argFill) termInput.value = command + ' ' + argFill;
    }

    function openProject(arg) {
      if (!arg) {
        appendLine(TERM.open_usage || '', 'muted');
        return;
      }
      var n = Number(arg);
      var card = /^\d+$/.test(arg) && n >= 1 && n <= 4 ? document.getElementById('projet-' + n) : null;
      if (!card) {
        appendLine(TERM.open_invalid || '', 'err');
        return;
      }
      if (filterButtons.length) applyFilter('all');
      if (card.hasAttribute('data-reveal') && !card.classList.contains('in-view')) {
        card.classList.add('in-view');
        if (revealObserver) revealObserver.unobserve(card);
      }
      var title = card.querySelector('.project-title');
      requestClose({
        focus: title,
        after: function () {
          card.scrollIntoView({ behavior: prefersReducedMotion() ? 'auto' : 'smooth', block: 'start' });
        }
      });
    }

    function setThemeFromTerminal(arg) {
      if (THEME_PREFS.indexOf(arg) === -1) {
        appendLine(TERM.theme_usage || '', 'muted');
        return;
      }
      applyTheme(arg, true);
      var label = arg;
      if (themeSelect) {
        var option = themeSelect.querySelector('option[value="' + arg + '"]');
        if (option) label = option.textContent || arg;
      }
      appendLine(String(TERM.theme_set || '{value}').replace('{value}', label), 'ok');
    }

    function setLangFromTerminal(arg) {
      if (['fr', 'en', 'ar'].indexOf(arg) === -1) {
        appendLine(TERM.lang_usage || '', 'muted');
        return;
      }
      var target = DATA.langPaths && DATA.langPaths[arg];
      appendLine(String(TERM.lang_set || '{value}').replace('{value}', arg.toUpperCase()), 'muted');
      if (target) {
        window.setTimeout(function () { window.location.href = target; }, prefersReducedMotion() ? 0 : 320);
      }
    }

    function handleCommand(raw) {
      var lower = raw.toLowerCase();
      var tokens = lower.split(/\s+/);
      var name = tokens[0];
      var arg = tokens[1] || '';

      if (name === 'clear') {
        termOutput.replaceChildren ? termOutput.replaceChildren() : (termOutput.textContent = '');
        return;
      }

      appendEcho(raw);

      switch (name) {
        case 'help':
          renderHelp();
          break;
        case 'whoami':
          appendBlock(TERM.whoami || '');
          break;
        case 'status':
          appendBlock(TERM.status || '');
          break;
        case 'skills':
          appendBlock(TERM.skills || '');
          break;
        case 'projects':
          appendLine(TERM.projects_intro || '', 'muted');
          (Array.isArray(TERM.projects_list) ? TERM.projects_list : []).forEach(function (line) { appendLine(line); });
          break;
        case 'open':
          openProject(arg);
          break;
        case 'contact':
          (Array.isArray(TERM.contact) ? TERM.contact : []).forEach(function (line) { appendLine(line); });
          break;
        case 'cv':
          appendLine(TERM.cv_open || '', 'muted');
          if (DATA.cvUrl) window.open(DATA.cvUrl, '_blank', 'noopener');
          break;
        case 'letter':
          appendLine(TERM.letter_open || '', 'muted');
          if (DATA.letterUrl) window.open(DATA.letterUrl, '_blank', 'noopener');
          break;
        case 'theme':
          setThemeFromTerminal(arg);
          break;
        case 'lang':
          setLangFromTerminal(arg);
          break;
        case 'exit':
          appendLine(TERM.exit_msg || '', 'muted');
          closing = true;
          closingTimer = window.setTimeout(function () {
            closingTimer = null;
            closing = false;
            requestClose(null);
          }, prefersReducedMotion() ? 0 : 320);
          break;
        default:
          appendLine(String(TERM.not_found || 'Unknown command: {cmd}').replace('{cmd}', raw), 'err');
      }
    }

    termForm.addEventListener('submit', function (event) {
      event.preventDefault();
      if (closing) return;
      var raw = termInput.value.trim();
      termInput.value = '';
      if (!raw) return;
      commandHistory.push(raw);
      if (commandHistory.length > 100) commandHistory.shift();
      historyIndex = commandHistory.length;
      handleCommand(raw);
    });

    termInput.addEventListener('input', function () {
      historyIndex = commandHistory.length;
    });

    termInput.addEventListener('keydown', function (event) {
      if (event.key === 'ArrowUp') {
        if (!commandHistory.length) return;
        event.preventDefault();
        if (historyIndex > 0) historyIndex -= 1;
        termInput.value = commandHistory[historyIndex] || '';
        try { termInput.setSelectionRange(termInput.value.length, termInput.value.length); } catch (err) { /* ignore */ }
      } else if (event.key === 'ArrowDown') {
        if (!commandHistory.length) return;
        event.preventDefault();
        if (historyIndex < commandHistory.length) historyIndex += 1;
        termInput.value = historyIndex >= commandHistory.length ? '' : (commandHistory[historyIndex] || '');
        try { termInput.setSelectionRange(termInput.value.length, termInput.value.length); } catch (err) { /* ignore */ }
      } else if (event.key === 'Tab') {
        if (event.shiftKey) return;
        event.preventDefault();
        completeInput();
      }
    });
  }
})();
