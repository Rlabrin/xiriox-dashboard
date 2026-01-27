f = 'frontend/src/App.js'
c = open(f).read()

# Find the exact pattern for the Ingresos vs Gastos section and add selector
old_pattern = ">Ingresos vs Gastos</h3>"
new_pattern = """>Ingresos vs Gastos</h3>
              <select 
                value={mesesMostrar} 
                onChange={(e) => setMesesMostrar(Number(e.target.value))}
                style={{ background: 'rgba(30,41,59,0.8)', color: '#f1f5f9', border: '1px solid rgba(255,255,255,0.1)', borderRadius: '6px', padding: '4px 8px', fontSize: '12px' }}
              >
                <option value={3}>3 meses</option>
                <option value={6}>6 meses</option>
                <option value={12}>12 meses</option>
                <option value={24}>24 meses</option>
              </select>"""

if old_pattern in c and '<select' not in c.split(old_pattern)[1][:200]:
    c = c.replace(old_pattern, new_pattern, 1)
    open(f, 'w').write(c)
    print("Selector added after title")
else:
    print("Pattern not found or selector already exists")
