import re

with open('/home/rolando_labrin_xiriox_com/xiriox-dashboard/backend/app.py', 'r') as f:
    content = f.read()

# Remove the old endpoint if exists and add the corrected one
old_endpoint_pattern = r"@app\.route\('/api/facturas-por-pagar'\).*?return jsonify\(\{'error': str\(e\)\}\), 500"

# New endpoint for facturas por cobrar (customer invoices pending payment)
new_endpoint = '''@app.route('/api/facturas-por-pagar')
def facturas_por_pagar():
    """Facturas por cobrar de clientes (pendientes de pago)"""
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        
        # Facturas de CLIENTES (out_invoice) con estado posted y pendientes de pago
        # out_invoice = factura de venta a cliente
        cur.execute("""
            SELECT 
                COUNT(*) as cantidad,
                COALESCE(SUM(amount_residual), 0) as total_pendiente,
                COALESCE(SUM(amount_total), 0) as total_facturado
            FROM account_move 
            WHERE move_type = 'out_invoice' 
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
        return jsonify({'error': str(e)}), 500'''

# Try to replace if exists
if "@app.route('/api/facturas-por-pagar')" in content:
    # Find and replace the entire function
    pattern = r"@app\.route\('/api/facturas-por-pagar'\)\ndef facturas_por_pagar\(\):.*?return jsonify\(\{'error': str\(e\)\}\), 500"
    content = re.sub(pattern, new_endpoint, content, flags=re.DOTALL)
    print("Endpoint actualizado: ahora usa out_invoice (facturas de clientes)")
else:
    # Add new endpoint before if __name__
    content = content.replace("if __name__", new_endpoint + "\n\nif __name__")
    print("Endpoint agregado: facturas de clientes pendientes de pago")

with open('/home/rolando_labrin_xiriox_com/xiriox-dashboard/backend/app.py', 'w') as f:
    f.write(content)

print("DONE - Backend corregido para mostrar facturas de clientes por cobrar")
