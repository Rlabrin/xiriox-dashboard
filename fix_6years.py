import re

f = '/home/rolando_labrin_xiriox_com/xiriox-dashboard/backend/app.py'
c = open(f).read()

# Change 6 months to 72 months (6 years)
old_interval = "INTERVAL '6 months'"
new_interval = "INTERVAL '72 months'"

if old_interval in c:
    c = c.replace(old_interval, new_interval)
    print(f"Changed '{old_interval}' to '{new_interval}'")
else:
    print("Pattern not found")

# Also update the comment
old_comment = "# Ingresos y gastos mensuales (ultimos 6 meses)"
new_comment = "# Ingresos y gastos mensuales (ultimos 6 años)"
c = c.replace(old_comment, new_comment)

open(f, 'w').write(c)
print("DONE - File saved")
