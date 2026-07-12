/* ═══════════════════════════════════════════════
   POS MARKET — Genel JavaScript
   ═══════════════════════════════════════════════ */

document.addEventListener('DOMContentLoaded', function () {

  // ── Sidebar toggle ─────────────────────────
  const toggleBtn = document.getElementById('sidebarToggle');
  const sidebar   = document.getElementById('sidebar');
  const main      = document.getElementById('mainContent');

  // Mobil overlay oluştur
  const overlay = document.createElement('div');
  overlay.className = 'sidebar-overlay';
  document.body.appendChild(overlay);

  if (toggleBtn) {
    toggleBtn.addEventListener('click', () => {
      const isMobile = window.innerWidth < 992;
      if (isMobile) {
        sidebar.classList.toggle('show');
        overlay.classList.toggle('show');
      } else {
        document.body.classList.toggle('sidebar-collapsed');
        localStorage.setItem('sidebarCollapsed', document.body.classList.contains('sidebar-collapsed'));
      }
    });
  }

  overlay.addEventListener('click', () => {
    sidebar.classList.remove('show');
    overlay.classList.remove('show');
  });

  // Sidebar durumu geri yükle
  if (localStorage.getItem('sidebarCollapsed') === 'true' && window.innerWidth >= 992) {
    document.body.classList.add('sidebar-collapsed');
  }

  // ── Flash mesajları otomatik kapat ─────────
  document.querySelectorAll('.alert.alert-success, .alert.alert-info').forEach(el => {
    setTimeout(() => {
      const bsAlert = bootstrap.Alert.getOrCreateInstance(el);
      if (bsAlert) bsAlert.close();
    }, 4000);
  });

  // ── Tablo satır tıklama ─────────────────────
  document.querySelectorAll('tr[data-href]').forEach(row => {
    row.style.cursor = 'pointer';
    row.addEventListener('click', () => window.location = row.dataset.href);
  });

  // ── Bildirim sayısı güncelle ─────────────────
  function updateNotifCount() {
    fetch('/notifications/unread-count')
      .then(r => r.json())
      .then(d => {
        const badge = document.querySelector('.notif-badge');
        if (badge) {
          badge.textContent = d.count;
          badge.style.display = d.count > 0 ? '' : 'none';
        }
      }).catch(() => {});
  }
  setInterval(updateNotifCount, 60000);

  // ── Tema uygulama ────────────────────────────
  const theme = localStorage.getItem('theme') || 'light';
  document.documentElement.setAttribute('data-bs-theme', theme);

});

// Sayısal formatlama yardımcısı
function formatMoney(n) {
  return parseFloat(n || 0).toLocaleString('tr-TR', { minimumFractionDigits: 2, maximumFractionDigits: 2 }) + ' ₺';
}

// Form temizle
function resetForm(formId) {
  const f = document.getElementById(formId);
  if (f) f.reset();
}
