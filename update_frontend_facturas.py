import re

with open('/home/rolando_labrin_xiriox_com/xiriox-dashboard/frontend/src/App.js', 'r') as f:
    content = f.read()

# 1. Add new state for facturasPorPagar
old_state = "const [topClientes, setTopClientes] = useState([]);"
new_state = """const [topClientes, setTopClientes] = useState([]);
  const [facturasPorPagar, setFacturasPorPagar] = useState({ cantidad: 0, total_pendiente: 0 });"""

if old_state in content:
    content = content.replace(old_state, new_state)
    print("1. Estado facturasPorPagar agregado")
else:
    print("1. WARN: No se encontró el estado topClientes")

# 2. Add fetch for facturas por pagar in useEffect
# Find the fetchData function and add the new fetch
old_fetch = "const facturasRes = await fetch('/api/facturas');"
new_fetch = """const facturasRes = await fetch('/api/facturas');
        const facturasPagarRes = await fetch('/api/facturas-por-pagar');"""

if old_fetch in content:
    content = content.replace(old_fetch, new_fetch)
    print("2. Fetch facturas-por-pagar agregado")
else:
    print("2. WARN: No se encontró el fetch de facturas")

# 3. Add the data processing for facturas por pagar
old_process = "const facturasData = await facturasRes.json();"
new_process = """const facturasData = await facturasRes.json();
        const facturasPagarData = await facturasPagarRes.json();
        setFacturasPorPagar(facturasPagarData);"""

if old_process in content:
    content = content.replace(old_process, new_process)
    print("3. Procesamiento de facturasPorPagar agregado")
else:
    print("3. WARN: No se encontró el procesamiento de facturas")

# 4. Update the KPI card to show real data
# Replace the hardcoded value with the dynamic one
old_kpi = """<h3 className="text-3xl font-bold text-white">
                  {formatCLP(data.facturas?.total || 0)}
                </h3>
                <p className="text-sm text-slate-400 mt-1">
                  <span className="text-emerald-400">↗</span> {data.facturas?.cantidad || 0} facturas
                </p>
              </div>
              <div className="w-12 h-12 bg-emerald-500/20 rounded-xl flex items-center justify-center">
                <svg className="w-6 h-6 text-emerald-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                </svg>
              </div>
            </div>
          </motion.div>"""

new_kpi = """<h3 className="text-3xl font-bold text-white">
                  {formatCLP(facturasPorPagar.total_pendiente || 0)}
                </h3>
                <p className="text-sm text-slate-400 mt-1">
                  <span className="text-red-400">↗</span> {facturasPorPagar.cantidad || 0} facturas
                </p>
              </div>
              <div className="w-12 h-12 bg-red-500/20 rounded-xl flex items-center justify-center">
                <svg className="w-6 h-6 text-red-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                </svg>
              </div>
            </div>
          </motion.div>"""

if old_kpi in content:
    content = content.replace(old_kpi, new_kpi)
    print("4. KPI actualizado con datos de facturas por pagar")
else:
    print("4. WARN: No se encontró el KPI para reemplazar, intentando alternativa...")
    # Try a simpler replacement
    content = content.replace(
        "formatCLP(data.facturas?.total || 0)",
        "formatCLP(facturasPorPagar.total_pendiente || 0)"
    )
    content = content.replace(
        "{data.facturas?.cantidad || 0} facturas",
        "{facturasPorPagar.cantidad || 0} facturas"
    )
    # Change color from emerald to red for "por pagar"
    content = content.replace(
        'bg-emerald-500/20 rounded-xl flex items-center justify-center">\n                <svg className="w-6 h-6 text-emerald-400"',
        'bg-red-500/20 rounded-xl flex items-center justify-center">\n                <svg className="w-6 h-6 text-red-400"'
    )
    print("4. Aplicada corrección alternativa")

with open('/home/rolando_labrin_xiriox_com/xiriox-dashboard/frontend/src/App.js', 'w') as f:
    f.write(content)

print("DONE - Frontend actualizado")
