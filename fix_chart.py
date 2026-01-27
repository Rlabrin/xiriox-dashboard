import re

f = 'frontend/src/App.js'
c = open(f).read()

# 1. Fix YAxis domain - use dataMax with padding multiplier
# Replace the current YAxis with proper domain and padding
old_yaxis = 'tickFormatter={formatCLP} domain={[0, "auto"]}'
new_yaxis = 'tickFormatter={formatCLP} domain={[0, dataMax => Math.ceil(dataMax * 1.1)]}'

if old_yaxis in c:
    c = c.replace(old_yaxis, new_yaxis)
    print("YAxis domain fixed")
else:
    # Try alternative pattern
    old_yaxis2 = 'tickFormatter={formatCLP} /><Tooltip'
    new_yaxis2 = 'tickFormatter={formatCLP} domain={[0, dataMax => Math.ceil(dataMax * 1.1)]} /><Tooltip'
    if old_yaxis2 in c:
        c = c.replace(old_yaxis2, new_yaxis2)
        print("YAxis domain added (alt)")
    else:
        print("YAxis pattern not found")

# 2. Add useState for date range filter if not present
if 'const [mesesMostrar' not in c:
    # Add state after other useState declarations
    state_pattern = r"(const \[data, setData\] = useState\(null\);)"
    state_replacement = r"\1\n  const [mesesMostrar, setMesesMostrar] = useState(6);"
    c = re.sub(state_pattern, state_replacement, c)
    print("Added mesesMostrar state")

# 3. Add filtered data computation
if 'const datosFiltrados' not in c:
    # Add filtered data computation before the return statement
    filter_code = '''
  // Filter data by selected months
  const datosFiltrados = data?.mensual ? data.mensual.slice(-mesesMostrar) : [];
'''
    # Insert before "if (loading)"
    c = c.replace('  if (loading)', filter_code + '  if (loading)')
    print("Added datosFiltrados computation")

# 4. Replace data.mensual with datosFiltrados in AreaChart
c = c.replace('<AreaChart data={data.mensual}>', '<AreaChart data={datosFiltrados}>')
print("Replaced data.mensual with datosFiltrados")

# 5. Add month selector UI before the chart title
selector_ui = '''<div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '10px' }}>
                <h3 style={{ color: '#f1f5f9', fontSize: '16px', fontWeight: 600, margin: 0, display: 'flex', alignItems: 'center', gap: '8px' }}><Users size={18} color={COLORS.primary} />Ingresos vs Gastos</h3>
                <select 
                  value={mesesMostrar} 
                  onChange={(e) => setMesesMostrar(Number(e.target.value))}
                  style={{ 
                    background: 'rgba(30,41,59,0.8)', 
                    color: '#f1f5f9', 
                    border: '1px solid rgba(255,255,255,0.1)', 
                    borderRadius: '6px', 
                    padding: '4px 8px',
                    fontSize: '12px'
                  }}
                >
                  <option value={3}>Últimos 3 meses</option>
                  <option value={6}>Últimos 6 meses</option>
                  <option value={12}>Últimos 12 meses</option>
                  <option value={24}>Últimos 24 meses</option>
                </select>
              </div>'''

# Find and replace the old title
old_title = "<h3 style={{ color: '#f1f5f9', fontSize: '16px', fontWeight: 600, marginBottom: '20px', display: 'flex', alignItems: 'center', gap: '8px' }}><Users size={18} color={COLORS.primary} />Ingresos vs Gastos (Últimos 6 meses)</h3>"

if old_title in c:
    c = c.replace(old_title, selector_ui)
    print("Added month selector UI")
else:
    print("Old title not found, trying alternative pattern")
    # Try a simpler pattern
    pattern = r">Ingresos vs Gastos \(Últimos 6 meses\)</h3>"
    if re.search(pattern, c):
        # Just update the title to be dynamic
        c = re.sub(pattern, ">Ingresos vs Gastos</h3>", c)
        print("Updated title (simplified)")

open(f, 'w').write(c)
print("DONE - File saved")
