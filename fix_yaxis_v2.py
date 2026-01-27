import re

f = 'frontend/src/App.js'
c = open(f).read()

# Strategy: Calculate max from filtered data and use it in YAxis domain
# First, let's see the current state of datosFiltrados and YAxis

# Find the datosFiltrados line
datos_match = re.search(r'const datosFiltrados = .*?;', c)
if datos_match:
    print(f"Current datosFiltrados: {datos_match.group()}")

# Find YAxis line  
yaxis_match = re.search(r'<YAxis[^/]*?/>', c)
if yaxis_match:
    print(f"Current YAxis: {yaxis_match.group()[:150]}...")

# New approach: Add a computed maxY value and use it
# 1. Add maxY calculation after datosFiltrados
old_datos = "const datosFiltrados = data?.mensual ? data.mensual.slice(-mesesMostrar) : [];"

new_datos = """const datosFiltrados = data?.mensual ? data.mensual.slice(-mesesMostrar) : [];
  const maxY = datosFiltrados.length > 0 
    ? Math.max(...datosFiltrados.map(d => Math.max(d.ingresos || 0, d.gastos || 0))) * 1.1 
    : 'auto';"""

if old_datos in c:
    c = c.replace(old_datos, new_datos)
    print("Added maxY calculation")
else:
    print("datosFiltrados pattern not found, trying alternative...")
    # Try to find and add after any datosFiltrados definition
    if "const datosFiltrados" in c and "const maxY" not in c:
        c = re.sub(
            r'(const datosFiltrados = [^;]+;)',
            r'''\1
  const maxY = datosFiltrados.length > 0 
    ? Math.max(...datosFiltrados.map(d => Math.max(d.ingresos || 0, d.gastos || 0))) * 1.1 
    : 'auto';''',
            c
        )
        print("Added maxY via regex")

# 2. Update YAxis to use maxY
# Replace domain={['auto', 'auto']} with domain={[0, maxY]}
c = re.sub(
    r"domain=\{\['auto', 'auto'\]\}",
    "domain={[0, maxY]}",
    c
)
print("Updated YAxis domain to use maxY")

open(f, 'w').write(c)
print("DONE - File saved")
