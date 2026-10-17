import os, re, sys

sys.stdout.reconfigure(encoding='utf-8')

# Search for any sentences mentioning shipping/delivery and time/days/hours/etc.
words = ['shipping', 'delivery', 'deliver', 'transit', 'dispatch', 'fulfill', 'carrier', 'arrive']

ignore_dirs = ['.git', 'node_modules', '.gemini', 'scratch']

results = []

for dirpath, dirnames, filenames in os.walk('.'):
    if any(x in dirpath for x in ignore_dirs):
        continue
    for fname in filenames:
        if fname.endswith(('.json', '.liquid', '.html')):
            fpath = os.path.join(dirpath, fname)
            with open(fpath, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            # find all text
            # remove svg paths
            content_clean = re.sub(r'<svg.*?</svg>', '', content, flags=re.DOTALL)
            lines = content_clean.splitlines()
            for idx, line in enumerate(lines, 1):
                lower = line.lower()
                if any(w in lower for w in ['shipping', 'delivery', 'deliver']) and any(t in lower for t in ['day', 'time', 'duration', 'hour', 'week', 'take', 'arrive', 'when', 'delay', 'transit', 'schedule', 'expect', 'standard', 'express']):
                    results.append((fpath, idx, line.strip()))

print(f"Total matching lines: {len(results)}")
for fpath, idx, line in results:
    if len(line) > 160:
        line = line[:160] + "..."
    print(f"{fpath}:{idx}: {line}")
