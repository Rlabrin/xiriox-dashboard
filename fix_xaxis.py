import re

f = '/home/rolando_labrin_xiriox_com/xiriox-dashboard/frontend/src/App.js'
content = open(f).read()

# Fix: El eje X del gráfico de área necesita interval calculado según mesesMostrar
# Agregar interval dinámico para que las etiquetas no se sobrepongan

# Buscar el XAxis del AreaChart (gráfico de curvas)
old_xaxis = '<XAxis dataKey="mes" stroke="#64748b" fontSize={12} />'
new_xaxis = '<XAxis dataKey="mes" stroke="#64748b" fontSize={12} interval={Math.max(0, Math.floor(datosFiltrados.length / 12) - 1)} angle={mesesMostrar > 24 ? -45 : 0} textAnchor={mesesMostrar > 24 ? "end" : "middle"} height={mesesMostrar > 24 ? 60 : 30} />'

if old_xaxis in content:
    content = content.replace(old_xaxis, new_xaxis)
    print("Fixed XAxis for AreaChart with dynamic interval")
else:
    print("Could not find XAxis pattern, trying alternative...")
    # Try finding with regex
    pattern = r'<XAxis dataKey="mes"[^/]*/>'
    if re.search(pattern, content):
        content = re.sub(pattern, new_xaxis, content, count=1)
        print("Fixed XAxis using regex")
    else:
        print("ERROR: Could not find XAxis to fix")

open(f, 'w').write(content)
print("DONE - XAxis fix applied")
