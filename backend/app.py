from flask import Flask, jsonify
from flask_cors import CORS
import psycopg2
from psycopg2.extras import RealDictCursor
from datetime import datetime
import os

app = Flask(__name__)
CORS(app)

def get_db_connection():
    return psycopg2.connect(
        host=os.environ.get('DB_HOST', 'xiriox_db19'),
        database=os.environ.get('DB_NAME', 'xiriox19'),
        user=os.environ.get('DB_USER', 'odoo17'),
        password=os.environ.get('DB_PASSWORD', 'X1r10x_S3cur3_2026!'),
        cursor_factory=RealDictCursor
    )

@app.route('/api/health')
def health():
    return jsonify({'status': 'ok', 'timestamp': datetime.now().isoformat()})

@app.route('/api/monedas/tasas')
def monedas_tasas():
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT DISTINCT ON (c.name)
                c.name as moneda,
                c.symbol,
                CASE 
                    WHEN r.rate > 0 THEN ROUND((1.0 / r.rate)::numeric, 2)
                    ELSE 0
                END as tasa,
                r.name as fecha
            FROM res_currency c
            JOIN res_currency_rate r ON c.id = r.currency_id
            WHERE c.name IN ('UF', 'CLF', 'USD', 'EUR')
            ORDER BY c.name, r.name DESC
        """)
        rows = cur.fetchall()
        result = []
        for r in rows:
            d = dict(r)
            if d['moneda'] == 'CLF':
                pass  # d['moneda'] = 'UF'
            result.append(d)
        cur.close()
        conn.close()
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/facturas/mensual')
def facturas_mensual():
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT
                TO_CHAR(DATE_TRUNC('month', invoice_date), 'YYYY-MM') as mes,
                COALESCE(SUM(amount_total_signed) FILTER (WHERE move_type = 'out_invoice'), 0) as ingresos,
                COALESCE(SUM(amount_total_signed) FILTER (WHERE move_type = 'in_invoice'), 0) as gastos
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

@app.route('/api/dashboard/completo')
def dashboard_completo():
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        
        # Facturas resumen
        cur.execute("""
            SELECT
                COUNT(*) FILTER (WHERE state = 'posted' AND move_type = 'out_invoice' AND payment_state IN ('not_paid', 'partial')) as facturas_emitidas,
                COUNT(*) FILTER (WHERE state = 'draft' AND move_type = 'out_invoice') as facturas_borrador,
                COALESCE(SUM(amount_total_signed) FILTER (WHERE state = 'posted' AND move_type = 'out_invoice' AND payment_state IN ('not_paid', 'partial')), 0) as total_emitidas,
                COALESCE(SUM(amount_total_signed) FILTER (WHERE state = 'draft' AND move_type = 'out_invoice'), 0) as total_borradores
            FROM account_move WHERE move_type = 'out_invoice'
        """)
        facturas = dict(cur.fetchone())
        
        # Ingresos y gastos mensuales (ultimos 6 años)
        cur.execute("""
            SELECT
                TO_CHAR(DATE_TRUNC('month', invoice_date), 'YYYY-MM') as mes,
                COALESCE(SUM(amount_total_signed) FILTER (WHERE move_type = 'out_invoice'), 0) as ingresos,
                COALESCE(SUM(amount_total_signed) FILTER (WHERE move_type = 'in_invoice'), 0) as gastos
            FROM account_move
            WHERE state = 'posted'
              AND move_type IN ('out_invoice', 'in_invoice')
              AND invoice_date >= CURRENT_DATE - INTERVAL '72 months'
            GROUP BY DATE_TRUNC('month', invoice_date)
            ORDER BY mes
        """)
        mensual = [dict(r) for r in cur.fetchall()]
        
        # CRM Pipeline - usando JSONB con es_CL o en_US
        cur.execute("""
            SELECT
                COALESCE(s.name->>'es_CL', s.name->>'en_US', 'Sin Etapa') as etapa,
                COUNT(l.id) as cantidad,
                COALESCE(SUM(l.expected_revenue), 0) as valor
            FROM crm_lead l
            LEFT JOIN crm_stage s ON l.stage_id = s.id
            WHERE l.active = true AND l.type = 'opportunity'
            GROUP BY s.name, s.sequence
            ORDER BY s.sequence NULLS LAST
        """)
        crm = [dict(r) for r in cur.fetchall()]
        
        # Total pipeline CRM
        cur.execute("""
            SELECT
                COUNT(*) as oportunidades,
                COALESCE(SUM(expected_revenue), 0) as valor_total
            FROM crm_lead
            WHERE active = true AND type = 'opportunity'
        """)
        crm_total = dict(cur.fetchone())
        
        # Proyectos
        cur.execute("""
            SELECT COUNT(*) as total FROM project_project WHERE active = true
        """)
        proyectos_total = cur.fetchone()['total']
        
        # Proyectos por estado - usando JSONB con es_CL o en_US
        cur.execute("""
            SELECT
                CASE
                    WHEN ps.name IS NULL THEN 'Sin Estado'
                    WHEN ps.name->>'es_CL' ILIKE '%progress%' OR ps.name->>'es_CL' ILIKE '%progreso%' THEN 'En Progreso'
                    WHEN ps.name->>'es_CL' ILIKE '%done%' OR ps.name->>'es_CL' ILIKE '%completado%' OR ps.name->>'es_CL' ILIKE '%terminado%' THEN 'Completado'
                    WHEN ps.name->>'es_CL' ILIKE '%cancel%' THEN 'Cancelado'
                    ELSE 'Planificacion'
                END as estado,
                COUNT(*) as cantidad
            FROM project_project p
            LEFT JOIN project_project_stage ps ON p.stage_id = ps.id
            WHERE p.active = true
            GROUP BY
                CASE
                    WHEN ps.name IS NULL THEN 'Sin Estado'
                    WHEN ps.name->>'es_CL' ILIKE '%progress%' OR ps.name->>'es_CL' ILIKE '%progreso%' THEN 'En Progreso'
                    WHEN ps.name->>'es_CL' ILIKE '%done%' OR ps.name->>'es_CL' ILIKE '%completado%' OR ps.name->>'es_CL' ILIKE '%terminado%' THEN 'Completado'
                    WHEN ps.name->>'es_CL' ILIKE '%cancel%' THEN 'Cancelado'
                    ELSE 'Planificacion'
                END
        """)
        proyectos = [dict(r) for r in cur.fetchall()]
        
        # Monedas (con calculo inverso para obtener valor en CLP)
        cur.execute("""
            SELECT DISTINCT ON (c.name)
                c.name as moneda,
                c.symbol,
                CASE 
                    WHEN r.rate > 0 THEN ROUND((1.0 / r.rate)::numeric, 2)
                    ELSE 0
                END as tasa,
                r.name as fecha
            FROM res_currency c
            JOIN res_currency_rate r ON c.id = r.currency_id
            WHERE c.name IN ('UF', 'CLF', 'USD', 'EUR')
            ORDER BY c.name, r.name DESC
        """)
        monedas_raw = cur.fetchall()
        monedas = {}
        for r in monedas_raw:
            d = dict(r)
            nombre = d['moneda']
            if nombre == 'CLF':
                nombre = 'UF'
            monedas[nombre] = {'valor': float(d['tasa']) if d['tasa'] else 0}
    
        cur.close()
        conn.close()
    
        return jsonify({
            'facturas': {'emitidas': {'cantidad': facturas['facturas_emitidas'], 'monto': float(facturas['total_emitidas']) if facturas['total_emitidas'] else 0}, 'borrador': {'cantidad': facturas['facturas_borrador'], 'monto': float(facturas['total_borradores']) if facturas['total_borradores'] else 0}},
            'mensual': mensual,
            'crm': crm,
            'crm_total': crm_total,
            'proyectos_total': proyectos_total,
            'proyectos': proyectos,
            'monedas': monedas,
            'actualizado': datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500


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
                COALESCE(SUM(amount_total_signed) FILTER (WHERE move_type = 'out_invoice'), 0) as ingresos,
                COALESCE(SUM(amount_total_signed) FILTER (WHERE move_type = 'in_invoice'), 0) as gastos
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
                COALESCE(SUM(am.amount_total_signed), 0) as total_facturado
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
                COALESCE(SUM(amount_total_signed) FILTER (WHERE move_type = 'out_invoice'), 0) as ingresos,
                COALESCE(SUM(amount_total_signed) FILTER (WHERE move_type = 'in_invoice'), 0) as gastos,
                COALESCE(SUM(amount_total_signed) FILTER (WHERE move_type = 'out_invoice'), 0) - 
                COALESCE(SUM(amount_total_signed) FILTER (WHERE move_type = 'in_invoice'), 0) as margen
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



@app.route('/api/facturas-por-pagar')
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
                COALESCE(SUM(amount_total_signed), 0) as total_pendiente,
                COALESCE(SUM(amount_total_signed), 0) as total_facturado
            FROM account_move 
            WHERE move_type = 'out_invoice' 
            AND state = 'posted'
            AND payment_state IN ('not_paid', 'partial')
        """)
        
        row = cur.fetchone()
        cur.close()
        conn.close()
        
        return jsonify({
            'cantidad': row['cantidad'] if row else 0,
            'total_pendiente': float(row['monto_total']) if row else 0,
            'total_facturado': float(row[2]) if row else 0
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/por-facturar')
def por_facturar():
    """Ordenes de venta pendientes de facturar"""
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT COUNT(*) as cantidad, COALESCE(SUM(amount_total), 0) as monto_total
            FROM sale_order
            WHERE invoice_status = 'to invoice' AND state IN ('sale', 'done')
        """)
        row = cur.fetchone()
        cur.close()
        conn.close()
        return jsonify({'cantidad': row['cantidad'] if row else 0, 'monto_total': float(row['monto_total']) if row else 0})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001, debug=True)
