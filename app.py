from flask import Flask, render_template, request, jsonify, session, redirect, url_for
import json, random, string
from datetime import datetime, timedelta

app = Flask(__name__)
app.secret_key = 'ecommerce-secret-2024'

PRODUCTS = [
    {"id": 1, "name": "Nike Air Max 270", "price": 1850000, "category": "Sepatu", "rating": 4.8, "reviews": 312,
     "stock": 15, "image": "👟", "color": "#FF6B35",
     "description": "Sepatu lari premium dengan teknologi Air Max terbaru, memberikan kenyamanan maksimal untuk aktivitas sehari-hari.",
     "specs": {"Bahan": "Mesh & Synthetic", "Ukuran": "38-44", "Warna": "Hitam/Putih", "Berat": "280g"}},
    {"id": 2, "name": "Samsung Galaxy S24", "price": 12500000, "category": "Smartphone", "rating": 4.9, "reviews": 876,
     "stock": 8, "image": "📱", "color": "#6C63FF",
     "description": "Smartphone flagship dengan kamera 200MP, layar Dynamic AMOLED 6.7 inci, dan baterai 5000mAh.",
     "specs": {"RAM": "12GB", "Storage": "256GB", "Kamera": "200MP", "Layar": "6.7 inch AMOLED"}},
    {"id": 3, "name": "MacBook Air M3", "price": 18900000, "category": "Laptop", "rating": 4.9, "reviews": 543,
     "stock": 5, "image": "💻", "color": "#00C49A",
     "description": "Laptop tipis bertenaga chip M3, performa luar biasa dengan daya tahan baterai hingga 18 jam.",
     "specs": {"Prosesor": "Apple M3", "RAM": "8GB Unified", "Storage": "256GB SSD", "Layar": "13.6 inch Liquid Retina"}},
    {"id": 4, "name": "Sony WH-1000XM5", "price": 4200000, "category": "Headphone", "rating": 4.7, "reviews": 421,
     "stock": 20, "image": "🎧", "color": "#FF4081",
     "description": "Headphone wireless dengan noise cancellation terbaik di kelasnya, suara premium dan baterai 30 jam.",
     "specs": {"Driver": "30mm", "ANC": "Yes", "Baterai": "30 jam", "Konektivitas": "Bluetooth 5.2"}},
    {"id": 5, "name": "iPad Pro 12.9 inch", "price": 16500000, "category": "Tablet", "rating": 4.8, "reviews": 289,
     "stock": 7, "image": "📟", "color": "#FFB300",
     "description": "Tablet pro dengan layar Liquid Retina XDR, chip M2, mendukung Apple Pencil dan Magic Keyboard.",
     "specs": {"Prosesor": "Apple M2", "RAM": "8GB", "Storage": "128GB", "Layar": "12.9 inch ProMotion"}},
    {"id": 6, "name": "Adidas Ultraboost 23", "price": 2350000, "category": "Sepatu", "rating": 4.6, "reviews": 198,
     "stock": 12, "image": "👟", "color": "#00BCD4",
     "description": "Sepatu lari dengan teknologi Boost energy return yang memberikan dorongan ekstra setiap langkah.",
     "specs": {"Bahan": "Primeknit+", "Ukuran": "38-46", "Warna": "Putih/Hitam", "Berat": "310g"}},
    {"id": 7, "name": "Canon EOS R50", "price": 9800000, "category": "Kamera", "rating": 4.7, "reviews": 167,
     "stock": 4, "image": "📷", "color": "#795548",
     "description": "Kamera mirrorless entry-level dengan sensor 24.2MP, video 4K, dan sistem AF cerdas.",
     "specs": {"Sensor": "24.2MP APS-C", "Video": "4K 30fps", "AF": "Dual Pixel CMOS II", "Layar": "3 inch Vari-angle"}},
    {"id": 8, "name": "Xiaomi Robot Vacuum S10", "price": 3200000, "category": "Smart Home", "rating": 4.5, "reviews": 234,
     "stock": 9, "image": "🤖", "color": "#9C27B0",
     "description": "Robot vacuum cleaner pintar dengan navigasi laser LiDAR, daya hisap 4000Pa, dan mopping otomatis.",
     "specs": {"Suction": "4000Pa", "Baterai": "5200mAh", "Navigasi": "LiDAR", "Mapping": "Multi-floor"}},
]

TRACKING_STAGES = [
    {"status": "Pesanan Dikonfirmasi", "icon": "✅", "desc": "Pesanan Anda telah berhasil dikonfirmasi"},
    {"status": "Sedang Dikemas", "icon": "📦", "desc": "Produk sedang dikemas di gudang kami"},
    {"status": "Dikirim ke Hub", "icon": "🚚", "desc": "Paket dalam perjalanan ke hub pengiriman"},
    {"status": "Di Hub Bandung", "icon": "🏭", "desc": "Paket telah tiba di hub Bandung"},
    {"status": "Dalam Pengiriman", "icon": "🛵", "desc": "Kurir sedang mengantar paket ke alamat Anda"},
    {"status": "Terkirim", "icon": "🏠", "desc": "Paket telah berhasil diterima"},
]

def format_price(p):
    return f"Rp {p:,.0f}".replace(",", ".")

@app.route('/')
def index():
    cart = session.get('cart', {})
    cart_count = sum(v['qty'] for v in cart.values())
    return render_template('index.html', products=PRODUCTS, cart_count=cart_count, format_price=format_price)

@app.route('/product/<int:product_id>')
def product_detail(product_id):
    product = next((p for p in PRODUCTS if p['id'] == product_id), None)
    if not product:
        return redirect(url_for('index'))
    cart = session.get('cart', {})
    cart_count = sum(v['qty'] for v in cart.values())
    related = [p for p in PRODUCTS if p['category'] == product['category'] and p['id'] != product_id][:3]
    return render_template('product_detail.html', product=product, related=related, cart_count=cart_count, format_price=format_price)

@app.route('/cart')
def cart():
    cart = session.get('cart', {})
    cart_items = []
    total = 0
    for pid, item in cart.items():
        product = next((p for p in PRODUCTS if p['id'] == int(pid)), None)
        if product:
            subtotal = product['price'] * item['qty']
            total += subtotal
            cart_items.append({**product, 'qty': item['qty'], 'subtotal': subtotal})
    cart_count = sum(v['qty'] for v in cart.values())
    shipping = 15000 if total > 0 and total < 500000 else 0
    return render_template('cart.html', cart_items=cart_items, total=total, shipping=shipping,
                           cart_count=cart_count, format_price=format_price)

@app.route('/checkout', methods=['GET', 'POST'])
def checkout():
    cart = session.get('cart', {})
    if not cart:
        return redirect(url_for('cart'))
    cart_items = []
    total = 0
    for pid, item in cart.items():
        product = next((p for p in PRODUCTS if p['id'] == int(pid)), None)
        if product:
            subtotal = product['price'] * item['qty']
            total += subtotal
            cart_items.append({**product, 'qty': item['qty'], 'subtotal': subtotal})
    if request.method == 'POST':
        order_id = 'ORD' + ''.join(random.choices(string.digits, k=8))
        session['last_order'] = {
            'id': order_id,
            'order_items': cart_items,
            'total': total,
            'name': request.form.get('name'),
            'address': request.form.get('address'),
            'phone': request.form.get('phone'),
            'payment': request.form.get('payment'),
            'date': datetime.now().strftime('%d %B %Y, %H:%M'),
            'estimated': (datetime.now() + timedelta(days=3)).strftime('%d %B %Y'),
        }
        session['cart'] = {}
        return redirect(url_for('order_success'))
    shipping = 15000 if total < 500000 else 0
    cart_count = 0
    return render_template('checkout.html', cart_items=cart_items, total=total,
                           shipping=shipping, cart_count=cart_count, format_price=format_price)

@app.route('/order-success')
def order_success():
    order = session.get('last_order')
    if not order:
        return redirect(url_for('index'))
    return render_template('order_success.html', order=order, format_price=format_price)

@app.route('/track/<order_id>')
def track_order(order_id):
    order = session.get('last_order', {})
    stage = random.randint(2, 4)
    timeline = []
    base = datetime.now() - timedelta(hours=stage * 3)
    for i, s in enumerate(TRACKING_STAGES[:stage+1]):
        timeline.append({**s, 'time': (base + timedelta(hours=i*3)).strftime('%d %b %Y, %H:%M'), 'done': True})
    for s in TRACKING_STAGES[stage+1:]:
        timeline.append({**s, 'time': '-', 'done': False})
    locations = [
        {"name": "Gudang Jakarta Selatan", "lat": -6.2607, "lng": 106.8178, "done": True},
        {"name": "Hub Pengiriman Bekasi", "lat": -6.2349, "lng": 106.9896, "done": stage >= 2},
        {"name": "Hub Bandung", "lat": -6.9175, "lng": 107.6191, "done": stage >= 3},
        {"name": "Lokasi Anda - Bandung", "lat": -6.9350, "lng": 107.6510, "done": stage >= 4},
    ]
    cart_count = sum(v['qty'] for v in session.get('cart', {}).values())
    return render_template('track_order.html', order_id=order_id, order=order,
                           timeline=timeline, locations=locations, stage=stage, cart_count=cart_count, format_price=format_price)

@app.route('/api/cart/add', methods=['POST'])
def add_to_cart():
    data = request.json
    cart = session.get('cart', {})
    pid = str(data['product_id'])
    cart[pid] = {'qty': cart.get(pid, {}).get('qty', 0) + 1}
    session['cart'] = cart
    total_items = sum(v['qty'] for v in cart.values())
    return jsonify({'success': True, 'cart_count': total_items})

@app.route('/api/cart/update', methods=['POST'])
def update_cart():
    data = request.json
    cart = session.get('cart', {})
    pid = str(data['product_id'])
    qty = int(data['qty'])
    if qty <= 0:
        cart.pop(pid, None)
    else:
        cart[pid] = {'qty': qty}
    session['cart'] = cart
    return jsonify({'success': True})

if __name__ == '__main__':
    app.run(debug=True, port=5000)
