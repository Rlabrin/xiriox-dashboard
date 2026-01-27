import re

f = '/home/rolando_labrin_xiriox_com/xiriox-dashboard/frontend/src/App.js'
c = open(f).read()

# Find and replace the options
old_options = """<option value={3}>3 meses</option>
              <option value={6}>6 meses</option>
              <option value={12}>12 meses</option>
              <option value={24}>24 meses</option>"""

new_options = """<option value={3}>3 meses</option>
              <option value={6}>6 meses</option>
              <option value={12}>12 meses</option>
              <option value={24}>24 meses</option>
              <option value={36}>3 años</option>
              <option value={48}>4 años</option>
              <option value={60}>5 años</option>
              <option value={72}>6 años</option>"""

if old_options in c:
    c = c.replace(old_options, new_options)
    print("Added new year options")
else:
    print("Pattern not found, trying alternative...")
    # Try line by line replacement
    c = c.replace('<option value={24}>24 meses</option>', 
                  '''<option value={24}>24 meses</option>
              <option value={36}>3 años</option>
              <option value={48}>4 años</option>
              <option value={60}>5 años</option>
              <option value={72}>6 años</option>''')
    print("Added options after 24 meses")

open(f, 'w').write(c)
print("DONE - File saved")
