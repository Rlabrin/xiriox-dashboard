import re

f = '/home/rolando_labrin_xiriox_com/xiriox-dashboard/backend/app.py'
content = open(f).read()

# New endpoints to add before the "if __name__" section
new_endpoints = '''
# ==================== NUEVAS METRICAS ====================

@app.route('/api/datos/anual')
def datos_anual():
    """Ingresos y gastos acumulados por año"""
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT
                EXTRACT(YEAR FROM invoice_date)::integer as anio,
                COALESCE(SUM(amount_total) FILTER (WHERE move_type = 'out_invoice'), 0) as ingresos,
                COALESCE(SUM(amount_total) FILTER (WHERE move_type = 'in_invoice'), 0) as gastos
            FROM account_move
            WHERE state = 'posted'
              AND move_type IN ('out_invoice', 'in_invoice')
              AND invoice_date >= CURRENT_DATE - INTERVAL '72 months'
            GROUP BY EXTRACT(YEAR FROM invoice_date)
            ORDER BY anio
        """)
        result = [dict(r) for r in cur.fetchall()]
        # Calcular margen para cada año
        for r in result:
            r['margen'] = r['ingresos'] - r['gastos']
        cur.close()
        conn.close()
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/datos/top-clientes')
def top_clientes():
    """Top 10 clientes por facturación"""
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT
                COALESCE(rp.name, 'Sin nombre') as cliente,
                COUNT(*) as num_facturas,
                COALESCE(SUM(am.amount_total), 0) as total_facturado
            FROM account_move am
            LEFT JOIN res_partner rp ON am.partner_id = rp.id
            WHERE am.state = 'posted'
              AND am.move_type = 'out_invoice'
              AND am.invoice_date >= CURRENT_DATE - INTERVAL '72 months'
            GROUP BY rp.id, rp.name
            ORDER BY total_facturado DESC
            LIMIT 10
        """)
        result = [dict(r) for r in cur.fetchall()]
        cur.close()
        conn.close()
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/datos/margen')
def margen_ganancia():
    """Margen de ganancia mensual (ingresos - gastos)"""
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT
                TO_CHAR(DATE_TRUNC('month', invoice_date), 'YYYY-MM') as mes,
                COALESCE(SUM(amount_total) FILTER (WHERE move_type = 'out_invoice'), 0) as ingresos,
                COALESCE(SUM(amount_total) FILTER (WHERE move_type = 'in_invoice'), 0) as gastos,
                COALESCE(SUM(amount_total) FILTER (WHERE move_type = 'out_invoice'), 0) - 
                COALESCE(SUM(amount_total) FILTER (WHERE move_type = 'in_invoice'), 0) as margen
            FROM account_move
            WHERE state = 'posted'
              AND move_type IN ('out_invoice', 'in_invoice')
              AND invoice_date >= CURRENT_DATE - INTERVAL '72 months'
            GROUP BY DATE_TRUNC('month', invoice_date)
            ORDER BY mes
        """)
        result = [dict(r) for r in cur.fetchall()]
        cur.close()
        conn.close()
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

'''

# Find the position of "if __name__" and insert before it
if_main_pattern = r"if __name__ == '__main__':"
if re.search(if_main_pattern, content):
    content = re.sub(if_main_pattern, new_endpoints + "\n" + if_main_pattern, content)
    print("Added new endpoints before if __name__")
else:
    # Append at the end if not found
    content += new_endpoints
    print("Appended new endpoints at the end")

open(f, 'w').write(content)
print("DONE - Backend updated with new metrics endpoints")
