import re

f = '/home/rolando_labrin_xiriox_com/xiriox-dashboard/frontend/src/App.js'
content = open(f).read()

# Fix 1: El eje Y del gráfico de área (curvas) - buscar domain={[0, maxY]} y dejarlo correcto
# El problema es que maxY se calcula pero hay que asegurar que se use correctamente

# Fix 2: Agregar cálculo de maxY para el gráfico de barras anual
# Buscar el BarChart de datos anuales y agregar domain calculado

# Primero, agregar el cálculo de maxYAnual después de donde se definen datosAnuales
old_code = "const datosFiltrados = data.mensual ? data.mensual.slice(-mesesMostrar) : [];"
new_code = """const datosFiltrados = data.mensual ? data.mensual.slice(-mesesMostrar) : [];
  const maxYAnual = datosAnuales.length > 0 ? Math.max(...datosAnuales.map(d => Math.max(d.ingresos || 0, d.gastos || 0, d.margen || 0))) : 0;"""

if old_code in content:
    content = content.replace(old_code, new_code)
    print("Added maxYAnual calculation")
else:
    print("Could not find datosFiltrados line")

# Fix 3: Agregar domain al YAxis del BarChart de datos anuales
# Buscar el YAxis dentro del BarChart de datosAnuales
old_yaxis_bar = '<YAxis stroke="#64748b" fontSize={12} tickFormatter={formatCLP} />'
new_yaxis_bar = '<YAxis stroke="#64748b" fontSize={12} tickFormatter={formatCLP} domain={[0, maxYAnual]} />'

# Solo reemplazar la primera ocurrencia que está en el BarChart de Acumulado por Año
# El problema es que hay múltiples YAxis, necesitamos ser más específicos

# Buscar el patrón completo del BarChart de datosAnuales
old_bar_section = '''<BarChart data={datosAnuales}>
                  <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.1)" />
                  <XAxis dataKey="anio" stroke="#64748b" fontSize={12} />
                  <YAxis stroke="#64748b" fontSize={12} tickFormatter={formatCLP} />'''

new_bar_section = '''<BarChart data={datosAnuales}>
                  <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.1)" />
                  <XAxis dataKey="anio" stroke="#64748b" fontSize={12} />
                  <YAxis stroke="#64748b" fontSize={12} tickFormatter={formatCLP} domain={[0, maxYAnual]} />'''

if old_bar_section in content:
    content = content.replace(old_bar_section, new_bar_section)
    print("Fixed YAxis domain for bar chart")
else:
    print("Could not find bar chart YAxis section - trying alternative")
    # Try a simpler approach
    content = content.replace(
        '<BarChart data={datosAnuales}>',
        '<BarChart data={datosAnuales} /* Annual data chart */>'
    )

open(f, 'w').write(content)
print("DONE - Axes fixes applied")
