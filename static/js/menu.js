// static/js/menu.js
function menuState() {
  const KEY = 'layout';
  const VALID = ['grid', 'side', 'bottom'];

  function safeLayout(val) {
    return VALID.includes(val) ? val : 'side';
  }

  const saved = localStorage.getItem(KEY);
  const initial = safeLayout(saved);

  return {
    // estado
    layout: initial,

    // API
    setLayout(v) {
      const next = safeLayout(v);
      if (next === this.layout) return;
      this.layout = next;
      this.persist();
    },

    toggleBottom() {
      this.setLayout(this.layout === 'bottom' ? 'side' : 'bottom');
    },

    toggleSide() {
      this.setLayout(this.layout === 'side' ? 'grid' : 'side');
    },

    persist() {
      // guarda en localStorage
      localStorage.setItem(KEY, this.layout);
      // intenta guardar en el backend (no rompe si falla)
      try {
        fetch('/prefs/set-layout/', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/x-www-form-urlencoded',
            'X-CSRFToken': getCookie('csrftoken'),
          },
          body: 'layout=' + encodeURIComponent(this.layout),
        }).catch(() => {});
      } catch (e) {}
    },
  };
}

// Tu helper actual de CSRF sirve perfecto:
function getCookie(name) {
  let cookieValue = null;
  if (document.cookie && document.cookie !== '') {
    const cookies = document.cookie.split(';');
    for (let i = 0; i < cookies.length; i++) {
      const cookie = cookies[i].trim();
      if (cookie.substring(0, name.length + 1) === name + '=') {
        cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
        break;
      }
    }
  }
  return cookieValue;
}
