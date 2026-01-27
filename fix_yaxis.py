import re

f = 'frontend/src/App.js'
c = open(f).read()

# The issue: domain={[0, dataMax => ...]} doesn't work well
# Solution: Use domain={['auto', 'auto']} for true auto-scaling
# or use a computed max value

# Replace the YAxis domain
old_domain = r"domain=\{\[0, dataMax => Math\.ceil\(dataMax \* 1\.1\)\]\}"
new_domain = "domain={['auto', 'auto']}"

if re.search(old_domain, c):
    c = re.sub(old_domain, new_domain, c)
    print("Fixed: Changed domain to ['auto', 'auto']")
else:
    print("Pattern not found, checking current domain...")
    # Find current YAxis line
    match = re.search(r'<YAxis[^>]+>', c)
    if match:
        print(f"Current YAxis: {match.group()[:100]}...")

open(f, 'w').write(c)
print("DONE")
