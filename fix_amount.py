import re

# Leer el archivo app.py
with open('/home/rolando_labrin_xiriox_com/xiriox-dashboard/backend/app.py', 'r') as f:
    content = f.read()

# Buscar y reemplazar el endpoint de facturas por pagar
old_query = """SELECT 
                    COUNT(*) as cantidad,
                    COALESCE(SUM(amount_residual), 0) as total_pendiente,
                    COALESCE(SUM(amount_total), 0) as total_facturado
                FROM account_move 
                WHERE move_type = 'out_invoice' 
                AND state = 'posted'
                AND payment_state IN ('not_paid', 'partial')"""

new_query = """SELECT 
                    COUNT(*) as cantidad,
                    COALESCE(SUM(amount_total_signed), 0) as total_pendiente
                FROM account_move 
                WHERE move_type = 'out_invoice' 
                AND state = 'posted'
                AND payment_state IN ('not_paid', 'partial')"""

if old_query in content:
    content = content.replace(old_query, new_query)
    
    # También actualizar el return del endpoint
    old_return = """return jsonify({
                'cantidad': row[0] if row else 0,
                'total_pendiente': float(row[1]) if row else 0,
                'total_facturado': float(row[2]) if row else 0
            })"""
    
    new_return = """return jsonify({
                'cantidad': row[0] if row else 0,
                'total_pendiente': float(row[1]) if row else 0
            })"""
    
    content = content.replace(old_return, new_return)
    
    with open('/home/rolando_labrin_xiriox_com/xiriox-dashboard/backend/app.py', 'w') as f:
        f.write(content)
    print("DONE - Backend actualizado para usar amount_total_signed")
else:
    print("No se encontró el query original, buscando alternativas...")
    # Mostrar el endpoint actual
    if 'facturas-por-pagar' in content:
        start = content.find("@app.route('/api/facturas-por-pagar')")
        end = content.find("@app.route", start + 10)
        if end == -1:
            end = len(content)
        print(content[start:end])
