# app.py - Aplicación principal Flask
from flask import Flask, render_template, request, jsonify, redirect, url_for, send_file
import sqlite3
import qrcode
from datetime import datetime, timedelta
import io
import base64
import json
import os

app = Flask(__name__)
app.secret_key = 'tu_clave_secreta_aqui'

# Configuración de la aplicación
CONFIG = {
    'lines': ['1', '3', '4', '5', '6', '7', 'BIB', 'H'],
    'sizes': ['500mL', '1000mL', '2250mL'],
    'products': {
        '1': ['Jugo Naranja', 'Jugo Manzana', 'Néctar Durazno'],
        '3': ['Agua Mineral', 'Agua Saborizada'],
        '4': ['Gaseosa Cola', 'Gaseosa Naranja'],
        '5': ['Bebida Isotónica', 'Bebida Energética'],
        '6': ['Té Helado', 'Café Frío'],
        '7': ['Leche Chocolatada', 'Yogur Bebible'],
        'BIB': ['Vino Tinto', 'Vino Blanco'],
        'H': ['Cerveza Rubia', 'Cerveza Negra']
    },
    'types': {
        'Jugo Naranja': ['Con Pulpa', 'Sin Pulpa', 'Light'],
        'Jugo Manzana': ['Natural', 'Con Vitamina C'],
        'Néctar Durazno': ['Regular', 'Diet'],
        'Agua Mineral': ['Con Gas', 'Sin Gas'],
        'Agua Saborizada': ['Limón', 'Naranja', 'Pomelo'],
        'Gaseosa Cola': ['Regular', 'Zero', 'Light'],
        'Gaseosa Naranja': ['Regular', 'Sin Azúcar'],
        'Bebida Isotónica': ['Limón', 'Naranja', 'Uva'],
        'Bebida Energética': ['Original', 'Sugar Free'],
        'Té Helado': ['Limón', 'Durazno', 'Verde'],
        'Café Frío': ['Americano', 'Con Leche', 'Cappuccino'],
        'Leche Chocolatada': ['Chocolate', 'Vainilla', 'Frutilla'],
        'Yogur Bebible': ['Natural', 'Frutilla', 'Durazno'],
        'Vino Tinto': ['Malbec', 'Cabernet', 'Merlot'],
        'Vino Blanco': ['Chardonnay', 'Sauvignon Blanc'],
        'Cerveza Rubia': ['Lager', 'Pilsner'],
        'Cerveza Negra': ['Porter', 'Stout']
    },
    'required_fields': {
        'Jugo Naranja': ['volumen', 'brix', 'acidez'],
        'Jugo Manzana': ['volumen', 'brix', 'acidez'],
        'Néctar Durazno': ['volumen', 'brix', 'acidez'],
        'Agua Mineral': ['ozono'],
        'Agua Saborizada': ['ozono'],
        'Gaseosa Cola': ['volumen', 'brix'],
        'Gaseosa Naranja': ['volumen', 'brix'],
        'Bebida Isotónica': ['volumen', 'acidez'],
        'Bebida Energética': ['volumen'],
        'Té Helado': ['volumen', 'acidez'],
        'Café Frío': ['volumen'],
        'Leche Chocolatada': ['volumen'],
        'Yogur Bebible': ['volumen', 'acidez'],
        'Vino Tinto': ['volumen', 'acidez'],
        'Vino Blanco': ['volumen', 'acidez'],
        'Cerveza Rubia': ['volumen'],
        'Cerveza Negra': ['volumen']
    },
    'expiration_days': {
        'Jugo Naranja': 90,
        'Jugo Manzana': 90,
        'Néctar Durazno': 90,
        'Agua Mineral': 720,
        'Agua Saborizada': 360,
        'Gaseosa Cola': 365,
        'Gaseosa Naranja': 365,
        'Bebida Isotónica': 180,
        'Bebida Energética': 540,
        'Té Helado': 120,
        'Café Frío': 90,
        'Leche Chocolatada': 30,
        'Yogur Bebible': 21,
        'Vino Tinto': 1095,
        'Vino Blanco': 1095,
        'Cerveza Rubia': 180,
        'Cerveza Negra': 180
    }
}


def init_db():
    """Inicializar la base de datos"""
    conn = sqlite3.connect('produccion.db')
    cursor = conn.cursor()

    cursor.execute('''
                   CREATE TABLE IF NOT EXISTS registros
                   (
                       id
                       TEXT
                       PRIMARY
                       KEY,
                       linea
                       TEXT
                       NOT
                       NULL,
                       producto
                       TEXT
                       NOT
                       NULL,
                       tamaño
                       TEXT
                       NOT
                       NULL,
                       tipo
                       TEXT
                       NOT
                       NULL,
                       fecha
                       TEXT
                       NOT
                       NULL,
                       hora
                       TEXT
                       NOT
                       NULL,
                       volumen
                       REAL,
                       brix
                       REAL,
                       acidez
                       REAL,
                       ozono
                       REAL,
                       vencimiento
                       TEXT
                       NOT
                       NULL,
                       timestamp
                       TEXT
                       NOT
                       NULL
                   )
                   ''')

    conn.commit()
    conn.close()


def generate_id():
    """Generar ID único alfanumérico"""
    now = datetime.now()
    date_str = now.strftime("%Y%m%d")
    time_str = now.strftime("%H%M")
    import random
    import string
    random_str = ''.join(random.choices(string.ascii_uppercase + string.digits, k=3))
    return f"{date_str}{time_str}{random_str}"


def generate_qr_code(data):
    """Generar código QR"""
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )

    # Crear string con todos los datos
    qr_data = f"ID:{data['id']}|Línea:{data['linea']}|Producto:{data['producto']}|Tamaño:{data['tamaño']}|Tipo:{data['tipo']}|Fecha:{data['fecha']}|Hora:{data['hora']}|Volumen:{data.get('volumen', '')}|Brix:{data.get('brix', '')}|Acidez:{data.get('acidez', '')}|Ozono:{data.get('ozono', '')}|Vencimiento:{data['vencimiento']}"

    qr.add_data(qr_data)
    qr.make(fit=True)

    img = qr.make_image(fill_color="black", back_color="white")

    # Convertir a base64 para mostrar en HTML
    img_buffer = io.BytesIO()
    img.save(img_buffer, 'PNG')
    img_buffer.seek(0)
    img_base64 = base64.b64encode(img_buffer.getvalue()).decode()

    return img_base64


def calculate_expiration(product, production_date):
    """Calcular fecha de vencimiento"""
    days = CONFIG['expiration_days'].get(product, 365)
    prod_date = datetime.strptime(production_date, "%d/%m/%Y")
    exp_date = prod_date + timedelta(days=days)
    return exp_date.strftime("%d/%m/%Y")


@app.route('/')
def index():
    """Página principal - formulario"""
    return render_template('index.html',
                           config=CONFIG,
                           new_id=generate_id())


@app.route('/api/products/<line>')
def get_products(line):
    """API para obtener productos por línea"""
    products = CONFIG['products'].get(line, [])
    return jsonify(products)


@app.route('/api/types/<product>')
def get_types(product):
    """API para obtener tipos por producto"""
    types = CONFIG['types'].get(product, [])
    return jsonify(types)


@app.route('/api/required_fields/<product>')
def get_required_fields(product):
    """API para obtener campos requeridos por producto"""
    fields = CONFIG['required_fields'].get(product, [])
    return jsonify(fields)


@app.route('/api/expiration')
def calculate_exp():
    """API para calcular vencimiento"""
    product = request.args.get('product')
    date = request.args.get('date')
    if product and date:
        exp_date = calculate_expiration(product, date)
        return jsonify({'expiration': exp_date})
    return jsonify({'error': 'Faltan parámetros'})


@app.route('/save', methods=['POST'])
def save_record():
    """Guardar registro en la base de datos"""
    data = request.form.to_dict()

    # Validar datos requeridos
    required_base = ['id', 'linea', 'producto', 'tamaño', 'tipo', 'fecha', 'hora']
    required_product = CONFIG['required_fields'].get(data.get('producto'), [])
    all_required = required_base + required_product

    missing = [field for field in all_required if not data.get(field)]
    if missing:
        return jsonify({'error': f'Faltan campos: {", ".join(missing)}'}), 400

    # Calcular vencimiento
    data['vencimiento'] = calculate_expiration(data['producto'], data['fecha'])
    data['timestamp'] = datetime.now().isoformat()

    # Guardar en base de datos
    conn = sqlite3.connect('produccion.db')
    cursor = conn.cursor()

    cursor.execute('''
                   INSERT INTO registros (id, linea, producto, tamaño, tipo, fecha, hora,
                                          volumen, brix, acidez, ozono, vencimiento, timestamp)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                   ''', (
                       data['id'], data['linea'], data['producto'], data['tamaño'],
                       data['tipo'], data['fecha'], data['hora'],
                       data.get('volumen') or None,
                       data.get('brix') or None,
                       data.get('acidez') or None,
                       data.get('ozono') or None,
                       data['vencimiento'], data['timestamp']
                   ))

    conn.commit()
    conn.close()

    return jsonify({'success': True, 'message': 'Registro guardado correctamente'})


@app.route('/records')
def records():
    """Página de consulta de registros"""
    # Obtener filtros
    search = request.args.get('search', '')
    line_filter = request.args.get('line', '')

    conn = sqlite3.connect('produccion.db')
    cursor = conn.cursor()

    query = "SELECT * FROM registros WHERE 1=1"
    params = []

    if search:
        query += " AND (id LIKE ? OR producto LIKE ? OR tipo LIKE ?)"
        search_param = f"%{search}%"
        params.extend([search_param, search_param, search_param])

    if line_filter:
        query += " AND linea = ?"
        params.append(line_filter)

    query += " ORDER BY timestamp DESC"

    cursor.execute(query, params)
    records = cursor.fetchall()
    conn.close()

    # Convertir a diccionarios
    columns = ['id', 'linea', 'producto', 'tamaño', 'tipo', 'fecha', 'hora',
               'volumen', 'brix', 'acidez', 'ozono', 'vencimiento', 'timestamp']
    records_list = [dict(zip(columns, record)) for record in records]

    return render_template('records.html',
                           records=records_list,
                           config=CONFIG,
                           search=search,
                           line_filter=line_filter)


@app.route('/qr/<record_id>')
def generate_qr(record_id):
    """Generar código QR para un registro"""
    conn = sqlite3.connect('produccion.db')
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM registros WHERE id = ?", (record_id,))
    record = cursor.fetchone()
    conn.close()

    if not record:
        return "Registro no encontrado", 404

    columns = ['id', 'linea', 'producto', 'tamaño', 'tipo', 'fecha', 'hora',
               'volumen', 'brix', 'acidez', 'ozono', 'vencimiento', 'timestamp']
    record_dict = dict(zip(columns, record))

    qr_base64 = generate_qr_code(record_dict)

    return render_template('qr_print.html',
                           record=record_dict,
                           qr_code=qr_base64)


@app.route('/config')
def config():
    """Página de configuración"""
    return render_template('config.html', config=CONFIG)


if __name__ == '__main__':
    init_db()
    print("🚀 Aplicación iniciando...")
    print("🌐 Accede desde cualquier dispositivo en la red local:")
    print("   http://localhost:5000")
    print("   http://192.168.1.X:5000 (donde X es tu IP local)")
    print("📱 Compatible con tablets y celulares")
    print("🖨️  Función de impresión de etiquetas incluida")
    app.run(debug=True, host='0.0.0.0', port=5000)