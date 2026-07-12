/* ═══════════════════════════════════════════════
   POS MARKET — Satış Ekranı JavaScript
   ═══════════════════════════════════════════════ */

let cart       = [];          // Sepet öğeleri
let payments   = [];          // Ödeme listesi
let saleTotal  = 0;           // Toplam tutar
let lastSaleId = null;        // Son satış ID

let pendingProduct = null;    // Kg/adet modalı için bekleyen ürün

// ── ÜRÜN ARAMA ────────────────────────────────
let searchTimer = null;
document.getElementById('searchInput').addEventListener('input', function () {
  clearTimeout(searchTimer);
  searchTimer = setTimeout(searchProducts, 300);
});

document.getElementById('searchInput').addEventListener('keydown', function (e) {
  if (e.key === 'Enter') { e.preventDefault(); searchProducts(); }
});

function searchProducts() {
  const q   = document.getElementById('searchInput').value.trim();
  const cat = document.getElementById('categoryFilter').value;
  if (!q && !cat) { document.getElementById('searchResults').innerHTML = ''; return; }

  fetch(`/pos/search-product?q=${encodeURIComponent(q)}&category_id=${cat}`)
    .then(r => r.json())
    .then(products => renderSearchResults(products));
}

function renderSearchResults(products) {
  const container = document.getElementById('searchResults');
  if (!products.length) {
    container.innerHTML = '<div class="col-12"><p class="text-muted text-center py-3">Ürün bulunamadı.</p></div>';
    return;
  }
  container.innerHTML = products.map(p => `
    <div class="col-6 col-md-4 col-lg-2">
      <div class="search-product-card" onclick="addToCart(${p.id}, '${escHtml(p.name)}', ${p.price}, ${p.vat_rate}, '${p.unit}', ${p.stock})">
        <div class="fw-semibold small text-truncate">${escHtml(p.name)}</div>
        <div class="text-primary fw-bold">${p.price.toFixed(2)} ₺</div>
        <small class="text-muted">${p.stock} ${p.unit}</small>
        ${p.stock <= 0 ? '<br><span class="badge bg-danger">Tükendi</span>' : ''}
      </div>
    </div>`).join('');
}

// ── SEPETE ÜRÜN EKLE ──────────────────────────
function addToCart(id, name, price, vat_rate, unit, stock) {
  // Kg / litre / metre ise miktar modal aç
  if (['kg', 'litre', 'metre'].includes(unit)) {
    pendingProduct = { id, name, price, vat_rate, unit, stock };
    document.getElementById('qtyModalTitle').textContent = `${name} — Miktar Gir`;
    document.getElementById('qtyUnit').textContent = unit;
    document.getElementById('qtyInput').value = '1';
    document.getElementById('qtyInput').step = '0.001';
    new bootstrap.Modal(document.getElementById('qtyModal')).show();
    setTimeout(() => document.getElementById('qtyInput').select(), 300);
    return;
  }
  _addToCartWithQty(id, name, price, vat_rate, unit, stock, 1);
}

function confirmQty() {
  if (!pendingProduct) return;
  const qty = parseFloat(document.getElementById('qtyInput').value) || 1;
  const p   = pendingProduct;
  bootstrap.Modal.getInstance(document.getElementById('qtyModal')).hide();
  _addToCartWithQty(p.id, p.name, p.price, p.vat_rate, p.unit, p.stock, qty);
  pendingProduct = null;
}

function _addToCartWithQty(id, name, price, vat_rate, unit, stock, qty) {
  const existing = cart.find(i => i.product_id === id);
  if (existing) {
    existing.quantity = roundQty(existing.quantity + qty, unit);
  } else {
    cart.push({
      product_id: id, name, unit_price: price,
      vat_rate, unit, stock,
      quantity: roundQty(qty, unit),
      discount_amount: 0, note: ''
    });
  }
  renderCart();
  document.getElementById('searchInput').value = '';
  document.getElementById('searchResults').innerHTML = '';
  document.getElementById('searchInput').focus();
}

function roundQty(qty, unit) {
  return ['kg', 'litre', 'metre'].includes(unit) ? Math.round(qty * 1000) / 1000 : Math.round(qty * 100) / 100;
}

// ── SEPET RENDER ──────────────────────────────
function renderCart() {
  const container = document.getElementById('cartItems');
  const emptyDiv  = document.getElementById('emptyCart');

  if (!cart.length) {
    container.innerHTML = '';
    emptyDiv && container.appendChild(emptyDiv.cloneNode(true));
    document.getElementById('payBtn').disabled = true;
    updateTotals();
    return;
  }

  container.innerHTML = cart.map((item, idx) => `
    <div class="cart-item" id="cartRow${idx}">
      <div class="d-flex align-items-center gap-2">
        <div class="flex-grow-1 min-w-0">
          <div class="cart-item-name">${escHtml(item.name)}</div>
          <div class="cart-item-price">${item.unit_price.toFixed(2)} ₺ × ${item.quantity} ${item.unit}
            ${item.discount_amount > 0 ? `<span class="text-danger ms-1">-${item.discount_amount.toFixed(2)} ₺</span>` : ''}
          </div>
        </div>
        <div class="d-flex align-items-center gap-1 flex-shrink-0">
          <button class="btn btn-outline-secondary qty-btn" onclick="changeQty(${idx}, -1)"><i class="bi bi-dash"></i></button>
          <input type="number" class="qty-input" value="${item.quantity}" min="0.001" step="${['kg','litre','metre'].includes(item.unit) ? '0.001' : '1'}"
                 onchange="setQty(${idx}, this.value)" onclick="this.select()">
          <button class="btn btn-outline-secondary qty-btn" onclick="changeQty(${idx}, 1)"><i class="bi bi-plus"></i></button>
        </div>
        <div class="fw-bold text-primary" style="min-width:70px;text-align:right">${lineTotal(item).toFixed(2)} ₺</div>
        <div class="d-flex gap-1">
          <button class="btn btn-sm btn-outline-warning qty-btn" onclick="openItemDiscount(${idx})" title="İndirim"><i class="bi bi-percent"></i></button>
          <button class="btn btn-sm btn-outline-info qty-btn" onclick="openItemNote(${idx})" title="Not"><i class="bi bi-chat-text"></i></button>
          <button class="btn btn-sm btn-outline-danger qty-btn" onclick="removeItem(${idx})" title="Kaldır"><i class="bi bi-x"></i></button>
        </div>
      </div>
      ${item.note ? `<div class="text-muted small mt-1 ps-1"><i class="bi bi-chat-text me-1"></i>${escHtml(item.note)}</div>` : ''}
    </div>`).join('');

  document.getElementById('payBtn').disabled = false;
  updateTotals();
}

function lineTotal(item) {
  return Math.max(0, item.unit_price * item.quantity - item.discount_amount);
}

// ── TOPLAM HESAPLA ────────────────────────────
function recalc() { updateTotals(); }

function updateTotals() {
  const subtotal    = cart.reduce((s, i) => s + i.unit_price * i.quantity, 0);
  const itemDisc    = cart.reduce((s, i) => s + i.discount_amount, 0);
  const basketPct   = parseFloat(document.getElementById('basketDiscountPct')?.value || 0);
  const basketAmt   = parseFloat(document.getElementById('basketDiscountAmt')?.value || 0);
  let   basketDisc  = 0;

  if (basketPct > 0) {
    basketDisc = (subtotal - itemDisc) * basketPct / 100;
    document.getElementById('basketDiscountAmt').value = '';
  } else if (basketAmt > 0) {
    basketDisc = Math.min(basketAmt, subtotal - itemDisc);
  }

  const taxable   = subtotal - itemDisc - basketDisc;
  const vatAmount = cart.reduce((s, i) => {
    const lt = Math.max(0, i.unit_price * i.quantity - i.discount_amount);
    return s + lt * i.vat_rate / 100;
  }, 0);
  const total = Math.max(0, taxable + vatAmount);

  saleTotal = parseFloat(total.toFixed(2));

  if (document.getElementById('subtotalDisplay'))
    document.getElementById('subtotalDisplay').textContent = subtotal.toFixed(2) + ' ₺';
  if (document.getElementById('discountDisplay'))
    document.getElementById('discountDisplay').textContent = '-' + (itemDisc + basketDisc).toFixed(2) + ' ₺';
  if (document.getElementById('vatDisplay'))
    document.getElementById('vatDisplay').textContent = vatAmount.toFixed(2) + ' ₺';
  if (document.getElementById('totalDisplay'))
    document.getElementById('totalDisplay').textContent = total.toFixed(2) + ' ₺';

  updatePaymentSummary();
}

// ── SEPET İŞLEMLERİ ───────────────────────────
function changeQty(idx, delta) {
  const item = cart[idx];
  const step = ['kg','litre','metre'].includes(item.unit) ? 0.1 : 1;
  item.quantity = Math.max(step, roundQty(item.quantity + delta * step, item.unit));
  renderCart();
}

function setQty(idx, val) {
  const qty = parseFloat(val);
  if (qty > 0) { cart[idx].quantity = qty; renderCart(); }
  else removeItem(idx);
}

function removeItem(idx) {
  cart.splice(idx, 1);
  renderCart();
}

function clearCart() {
  if (!cart.length) return;
  if (!confirm('Sepeti temizlemek istiyor musunuz?')) return;
  cart = [];
  payments = [];
  document.getElementById('basketDiscountPct').value = '';
  document.getElementById('basketDiscountAmt').value = '';
  renderCart();
}

// ── İNDİRİM / NOT ────────────────────────────
function openItemDiscount(idx) {
  const disc = prompt(`"${cart[idx].name}" için indirim tutarı (₺):`,
    cart[idx].discount_amount > 0 ? cart[idx].discount_amount : '');
  if (disc === null) return;
  const v = parseFloat(disc) || 0;
  cart[idx].discount_amount = Math.min(v, cart[idx].unit_price * cart[idx].quantity);
  renderCart();
}

function openItemNote(idx) {
  const note = prompt(`"${cart[idx].name}" için not:`, cart[idx].note || '');
  if (note === null) return;
  cart[idx].note = note;
  renderCart();
}

// ── ÖDEME ─────────────────────────────────────
let selectedMethod = 'cash';

document.addEventListener('DOMContentLoaded', function () {
  document.querySelectorAll('.pay-method-btn').forEach(btn => {
    btn.addEventListener('click', function () {
      document.querySelectorAll('.pay-method-btn').forEach(b => b.classList.remove('selected'));
      this.classList.add('selected');
      selectedMethod = this.dataset.method;

      // Nakit için kalan tutarı otomatik doldur
      const remaining = getRemainingAmount();
      if (remaining > 0) {
        document.getElementById('payAmount').value = remaining.toFixed(2);
      }
    });
  });
});

function openPayment() {
  if (!cart.length) return;
  payments = [];
  document.getElementById('paymentsList').innerHTML = '';
  document.getElementById('payTotal').textContent = saleTotal.toFixed(2) + ' ₺';
  document.getElementById('pm_total').textContent  = saleTotal.toFixed(2) + ' ₺';

  // Varsayılan: nakit seç ve tutarı doldur
  document.querySelectorAll('.pay-method-btn').forEach(b => b.classList.remove('selected'));
  document.querySelector('[data-method="cash"]').classList.add('selected');
  selectedMethod = 'cash';
  document.getElementById('payAmount').value = saleTotal.toFixed(2);

  updatePaymentSummary();
  new bootstrap.Modal(document.getElementById('paymentModal')).show();
  setTimeout(() => document.getElementById('payAmount').select(), 400);
}

function addPayment() {
  const amount = parseFloat(document.getElementById('payAmount').value) || 0;
  if (amount <= 0) { alert('Geçerli bir tutar girin.'); return; }

  const remaining = getRemainingAmount();
  if (remaining <= 0) { alert('Ödeme zaten tamamlandı.'); return; }

  const methodLabels = {
    cash:'Nakit', card_credit:'Kredi Kartı', card_debit:'Banka Kartı',
    qr:'QR Ödeme', credit_account:'Veresiye', gift_voucher:'Hediye Çeki'
  };

  payments.push({ method: selectedMethod, amount: Math.min(amount, remaining + 0.01) });
  renderPaymentsList(methodLabels);
  updatePaymentSummary();
  document.getElementById('payAmount').value = '';

  // Tamamlandıysa butonu etkinleştir
  const paid = payments.reduce((s, p) => s + p.amount, 0);
  document.getElementById('completeSaleBtn').disabled = paid < saleTotal - 0.01;
}

function renderPaymentsList(labels) {
  document.getElementById('paymentsList').innerHTML = payments.map((p, i) => `
    <div class="d-flex justify-content-between align-items-center p-2 mb-1 bg-light rounded">
      <span>${labels[p.method] || p.method}</span>
      <div class="d-flex align-items-center gap-2">
        <strong>${p.amount.toFixed(2)} ₺</strong>
        <button class="btn btn-sm btn-outline-danger py-0" onclick="removePayment(${i})"><i class="bi bi-x"></i></button>
      </div>
    </div>`).join('');
}

function removePayment(idx) {
  payments.splice(idx, 1);
  const methodLabels = {
    cash:'Nakit', card_credit:'Kredi Kartı', card_debit:'Banka Kartı',
    qr:'QR Ödeme', credit_account:'Veresiye', gift_voucher:'Hediye Çeki'
  };
  renderPaymentsList(methodLabels);
  updatePaymentSummary();
  const paid = payments.reduce((s, p) => s + p.amount, 0);
  document.getElementById('completeSaleBtn').disabled = paid < saleTotal - 0.01;
}

function getRemainingAmount() {
  const paid = payments.reduce((s, p) => s + p.amount, 0);
  return Math.max(0, saleTotal - paid);
}

function updatePaymentSummary() {
  const paid      = payments.reduce((s, p) => s + p.amount, 0);
  const remaining = Math.max(0, saleTotal - paid);
  const change    = Math.max(0, paid - saleTotal);

  const el = (id) => document.getElementById(id);
  if (el('pm_paid'))      el('pm_paid').textContent      = paid.toFixed(2) + ' ₺';
  if (el('pm_remaining')) el('pm_remaining').textContent = remaining.toFixed(2) + ' ₺';
  if (el('pm_change'))    el('pm_change').textContent    = change.toFixed(2) + ' ₺';
}

// ── SATIŞI TAMAMLA ────────────────────────────
function completeSale() {
  const btn = document.getElementById('completeSaleBtn');
  btn.disabled = true;
  btn.innerHTML = '<span class="spinner-border spinner-border-sm me-1"></span>İşleniyor...';

  const basketPct = parseFloat(document.getElementById('basketDiscountPct')?.value || 0);
  const basketAmt = parseFloat(document.getElementById('basketDiscountAmt')?.value || 0);
  const subtotal  = cart.reduce((s, i) => s + i.unit_price * i.quantity, 0);
  const itemDisc  = cart.reduce((s, i) => s + i.discount_amount, 0);
  const basketDisc= basketPct > 0
    ? (subtotal - itemDisc) * basketPct / 100
    : Math.min(basketAmt, subtotal - itemDisc);

  const customerId = document.getElementById('customerSelect')?.value || null;
  const note       = document.getElementById('saleNote')?.value || '';

  const payload = {
    items: cart.map(i => ({
      product_id: i.product_id,
      quantity: i.quantity,
      unit_price: i.unit_price,
      vat_rate: i.vat_rate,
      discount_amount: i.discount_amount,
      note: i.note
    })),
    payments,
    customer_id: customerId || null,
    basket_discount: basketDisc,
    note
  };

  fetch('/pos/complete-sale', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload)
  })
  .then(r => r.json())
  .then(d => {
    if (d.success) {
      lastSaleId = d.sale_id;
      bootstrap.Modal.getInstance(document.getElementById('paymentModal')).hide();
      document.getElementById('successSaleNo').textContent = d.sale_number;
      document.getElementById('successChange').textContent  = d.change.toFixed(2);
      new bootstrap.Modal(document.getElementById('successModal')).show();
      cart = [];
      payments = [];
      renderCart();
    } else {
      alert('Hata: ' + d.message);
      btn.disabled = false;
      btn.innerHTML = '<i class="bi bi-check-circle me-1"></i>Satışı Tamamla';
    }
  })
  .catch(() => {
    alert('Bağlantı hatası. Lütfen tekrar deneyin.');
    btn.disabled = false;
    btn.innerHTML = '<i class="bi bi-check-circle me-1"></i>Satışı Tamamla';
  });
}

// ── KUPON KODU ────────────────────────────────
function applyCoupon() {
  const code = document.getElementById('couponInput')?.value.trim();
  if (!code) return;
  alert(`Kupon kodu "${code}" uygulandı. (Sunucu taraflı kontrol satış tamamlanırken yapılır)`);
}

// ── FİŞ / YENİ SATIŞ ──────────────────────────
function printReceipt() {
  if (lastSaleId) window.open(`/pos/receipt/${lastSaleId}`, '_blank');
}

function newSale() {
  bootstrap.Modal.getInstance(document.getElementById('successModal')).hide();
  document.getElementById('customerSelect').value = '';
  document.getElementById('basketDiscountPct').value = '';
  document.getElementById('basketDiscountAmt').value = '';
  document.getElementById('saleNote').value = '';
  document.getElementById('completeSaleBtn').disabled = true;
  document.getElementById('completeSaleBtn').innerHTML = '<i class="bi bi-check-circle me-1"></i>Satışı Tamamla';
}

// ── PARK ET / DEVAM ET ───────────────────────
function parkSale() {
  if (!cart.length) { alert('Sepet boş.'); return; }
  const label = prompt('Bu satışa bir isim verin:', 'Bekleyen Müşteri');
  if (label === null) return;

  fetch('/pos/park-sale', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ label, items: cart })
  })
  .then(r => r.json())
  .then(d => {
    if (d.success) {
      cart = [];
      renderCart();
      alert(`Satış "${label}" olarak beklemeye alındı.`);
      location.reload(); // Bekleyen listesini güncelle
    }
  });
}

function resumeSale(id) {
  fetch(`/pos/resume-sale/${id}`)
    .then(r => r.json())
    .then(d => {
      if (d.success) {
        cart = d.items.map(i => ({
          product_id: i.product_id, name: i.name,
          unit_price: i.unit_price, vat_rate: i.vat_rate,
          unit: i.unit, stock: i.stock,
          quantity: i.quantity, discount_amount: i.discount_amount || 0, note: i.note || ''
        }));
        renderCart();
        bootstrap.Modal.getInstance(document.getElementById('pendingModal'))?.hide();
      }
    });
}

function deletePending(id) {
  if (!confirm('Bekleyen satışı silmek istiyor musunuz?')) return;
  fetch(`/pos/delete-pending/${id}`, { method: 'POST' })
    .then(r => r.json())
    .then(d => { if (d.success) location.reload(); });
}

// ── YARDIMCI ─────────────────────────────────
function escHtml(s) {
  return String(s)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}
