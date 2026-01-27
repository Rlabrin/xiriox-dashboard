import re

# Read the current app.py
with open('/home/rolando_labrin_xiriox_com/xiriox-dashboard/backend/app.py', 'r') as f:
    content = f.read()

# New endpoint for facturas por pagar (vendor bills)
new_endpoint = '''
@app.route('/api/facturas-por-pagar')
def facturas_por_pagar():
    """Facturas por pagar (facturas de proveedores pendientes)"""
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        
        # Facturas de proveedor (in_invoice) con estado posted y pendientes de pago
        cur.execute("""
            SELECT 
                COUNT(*) as cantidad,
                COALESCE(SUM(amount_residual), 0) as total_pendiente,
                COALESCE(SUM(amount_total), 0) as total_facturado
            FROM account_move 
            WHERE move_type = 'in_invoice' 
            AND state = 'posted'
            AND payment_state IN ('not_paid', 'partial')
        """)
        
        row = cur.fetchone()
        cur.close()
        conn.close()
        
        return jsonify({
            'cantidad': row[0] if row else 0,
            'total_pendiente': float(row[1]) if row else 0,
            'total_facturado': float(row[2]) if row else 0
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

'''

# Insert before if __name__
if "if __name__" in content:
    content = content.replace("if __name__", new_endpoint + "\nif __name__")
    
    with open('/home/rolando_labrin_xiriox_com/xiriox-dashboard/backend/app.py', 'w') as f:
        f.write(content)
    print("Endpoint /api/facturas-por-pagar agregado exitosamente")
else:
    print("ERROR: No se encontró el punto de inserción")
