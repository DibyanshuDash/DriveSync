import os

img_dir = os.path.join(os.path.dirname(__file__), '..', 'app', 'static', 'img')
os.makedirs(img_dir, exist_ok=True)

cars = {
    'swift': {'name': 'Hatchback', 'color': '#ef4444', 'body': 'M 40,90 Q 70,85 100,55 Q 150,45 220,55 Q 260,80 270,90 L 280,105 Q 280,115 270,115 L 40,115 Z'},
    'city': {'name': 'Sedan', 'color': '#2563eb', 'body': 'M 25,90 Q 60,85 95,58 Q 160,50 215,60 Q 265,85 285,92 L 290,105 Q 290,115 275,115 L 35,115 Z'},
    'creta': {'name': 'Compact SUV', 'color': '#f59e0b', 'body': 'M 30,90 Q 60,78 95,48 Q 180,45 240,50 Q 275,75 285,92 L 285,115 Q 285,120 270,120 L 30,120 Z'},
    'innova': {'name': 'MPV 7-Seater', 'color': '#64748b', 'body': 'M 30,90 Q 60,70 100,45 Q 210,42 265,55 Q 280,75 285,95 L 285,120 L 30,120 Z'},
    'nexon_ev': {'name': 'Electric EV', 'color': '#10b981', 'body': 'M 35,90 Q 65,75 100,48 Q 175,45 235,52 Q 270,75 280,92 L 280,118 L 35,118 Z'},
    'bmw': {'name': 'Luxury Sport', 'color': '#4f46e5', 'body': 'M 20,95 Q 60,88 105,62 Q 175,54 225,62 Q 275,85 295,95 L 295,112 L 25,112 Z'}
}

svg_template = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 160" width="320" height="160">
  <defs>
    <linearGradient id="grad_{key}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{color}" stop-opacity="0.9"/>
      <stop offset="100%" stop-color="#0f172a" stop-opacity="0.95"/>
    </linearGradient>
    <filter id="glow">
      <feDropShadow dx="0" dy="8" stdDeviation="6" flood-color="#000" flood-opacity="0.2"/>
    </filter>
  </defs>
  <ellipse cx="160" cy="145" rx="130" ry="12" fill="#cbd5e1" opacity="0.6" />
  <path d="{body}" fill="url(#grad_{key})" filter="url(#glow)" />
  <path d="M 105,60 Q 155,54 210,60 L 225,82 L 95,82 Z" fill="#e2e8f0" opacity="0.85" />
  <line x1="160" y1="57" x2="160" y2="82" stroke="#334155" stroke-width="2.5" />
  <path d="M 265,88 L 285,92 L 280,98 Z" fill="#fef08a" />
  <path d="M 28,90 L 38,90 L 35,98 Z" fill="#ef4444" />
  <circle cx="80" cy="120" r="22" fill="#1e293b" />
  <circle cx="80" cy="120" r="14" fill="#94a3b8" />
  <circle cx="80" cy="120" r="6" fill="#475569" />
  <circle cx="240" cy="120" r="22" fill="#1e293b" />
  <circle cx="240" cy="120" r="14" fill="#94a3b8" />
  <circle cx="240" cy="120" r="6" fill="#475569" />
</svg>'''

for key, data in cars.items():
    svg_content = svg_template.format(key=key, color=data['color'], body=data['body'])
    svg_path = os.path.join(img_dir, f'{key}.svg')
    png_path = os.path.join(img_dir, f'{key}.png')
    with open(svg_path, 'w', encoding='utf-8') as f:
        f.write(svg_content)
    with open(png_path, 'w', encoding='utf-8') as f:
        f.write(svg_content)

print('Generated vehicle graphics successfully in:', img_dir)
