import re

with open('/home/rolando_labrin_xiriox_com/xiriox-dashboard/frontend/src/App.js', 'r') as f:
    content = f.read()

# 1. Add new state for facturasPorCobrar
if "facturasPorCobrar" not in content:
    old_state = "const [topClientes, setTopClientes] = useState([]);"
    new_state = """const [topClientes, setTopClientes] = useState([]);
  const [facturasPorCobrar, setFacturasPorCobrar] = useState({ cantidad: 0, total_pendiente: 0 });"""
    content = content.replace(old_state, new_state)
    print("1. Estado facturasPorCobrar agregado")
else:
    print("1. Estado ya existe")

# 2. Add fetch in useEffect - find a good insertion point
if "facturas-por-pagar" not in content:
    # Add after the mensual fetch
    old_fetch = "const mensualRes = await fetch('/api/datos/mensual');"
    new_fetch = """const mensualRes = await fetch('/api/datos/mensual');
        const facturasPorCobrarRes = await fetch('/api/facturas-por-pagar');"""
    content = content.replace(old_fetch, new_fetch)
    print("2. Fetch facturas-por-pagar agregado")
else:
    print("2. Fetch ya existe")

# 3. Add data processing
if "setFacturasPorCobrar" not in content:
    old_process = "const mensualData = await mensualRes.json();"
    new_process = """const mensualData = await mensualRes.json();
        const facturasPorCobrarData = await facturasPorCobrarRes.json();
        setFacturasPorCobrar(facturasPorCobrarData);"""
    content = content.replace(old_process, new_process)
    print("3. Procesamiento facturasPorCobrar agregado")
else:
    print("3. Procesamiento ya existe")

# 4. Update KPI card - cambiar el texto y usar los datos reales
# Cambiar "Facturas por Pagar" a "Facturas por Cobrar" y usar los datos del nuevo endpoint
content = content.replace("Facturas por Pagar", "Facturas por Cobrar")

# Replace data source for the first KPI card
content = content.replace(
    "formatCLP(data.facturas?.total || 0)",
    "formatCLP(facturasPorCobrar.total_pendiente || 0)"
)
content = content.replace(
    "{data.facturas?.cantidad || 0} facturas",
    "{facturasPorCobrar.cantidad || 0} facturas pendientes"
)
print("4. KPI actualizado para mostrar facturas por cobrar")

with open('/home/rolando_labrin_xiriox_com/xiriox-dashboard/frontend/src/App.js', 'w') as f:
    f.write(content)

print("DONE - Frontend actualizado para facturas por cobrar")
