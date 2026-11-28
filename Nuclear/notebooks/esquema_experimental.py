# ==============================================================================
# ESQUEMA EXPERIMENTAL DE LA MEDICIÓN DE ATENUACIÓN (CLASE 3), VISTA DESDE ARRIBA
# ==============================================================================
# Genera resultados/esquema_atenuacion.png y .pdf. Las medidas están en cm y
# respetan las proporciones del armado real (ver datos/LEEME.md).
# Uso: python notebooks/esquema_experimental.py
import sys
from pathlib import Path

RAIZ = next(p for p in [Path(__file__).resolve(), *Path(__file__).resolve().parents]
            if (p / 'src' / 'rutas.py').exists())
sys.path.insert(0, str(RAIZ))
from src.rutas import RESULTADOS

import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, FancyBboxPatch, Rectangle

plt.style.use('dark_background')

# 1. Medidas del armado [cm]
R_CARCASA = 2.85        # carcasa de aluminio, Ø ≈ 5.7 cm
R_CRISTAL = 2.54        # NaI(Tl) 2" × 2"
L_CRISTAL = 5.08
CAJA = 6.7              # caja de acrílico (lado exterior)
D = 10.0                # cara de la caja → cara del detector
X_LAM1 = 2.5            # primera lámina, a 2.5 cm de la caja
E_LAM = 0.5             # espesor de cada lámina de Cu
LADO_LAM = 5.0          # láminas de 5 × 5 cm
X_DET = D
X_PMT_FIN = X_DET + 17

PLOMO = '#9aa3ad'
COL = {'caja': '#7fd4ff', 'fuente': '#ff8fc8', 'cu': '#e08a4f', 'det': '#c8d0d8',
       'cristal': '#b6ff7f', 'gamma': '#ffe066', 'texto': 'white', 'cota': '#cccccc'}

fig, ax = plt.subplots(figsize=(15, 6.5))

# 2. Blindaje: canal de ladrillos de plomo (paredes laterales y fondo)
for y0 in (R_CARCASA + 0.3, -(R_CARCASA + 0.3) - 5):
    ax.add_patch(Rectangle((-CAJA - 1, y0), X_DET + 8 + CAJA + 1, 5, fc=PLOMO, ec='k', lw=0.8, alpha=0.35))
ax.add_patch(Rectangle((-CAJA - 6, -(R_CARCASA + 5.3)), 5, 2 * (R_CARCASA + 5.3),
                       fc=PLOMO, ec='k', lw=0.8, alpha=0.35))
ax.text(X_DET / 2, R_CARCASA + 2.8, 'Ladrillos de plomo (blindaje)', ha='center', va='center',
        color='w', fontsize=11)

# 3. Fuente: bolsita con camisas de Sol de Noche (²³²Th) dentro de la caja de acrílico
ax.add_patch(Rectangle((-CAJA, -CAJA / 2), CAJA, CAJA, fc='none', ec=COL['caja'], lw=2))
ax.add_patch(Ellipse((-1.9, 0), 3.4, 5.0, fc=COL['fuente'], ec='w', lw=1, alpha=0.75))
ax.text(-1.9, 0, 'camisas\n²³²Th', ha='center', va='center', fontsize=10, color='k', weight='bold')
ax.text(-CAJA / 2, -CAJA / 2 - 0.7, 'Caja de acrílico\ncon la bolsita', ha='center', va='top',
        color=COL['caja'], fontsize=10)

# 4. Láminas: la primera fija a 2.5 cm de la caja, las siguientes se agregan del lado de la fuente
for i in range(4):
    x = X_LAM1 - i * E_LAM
    ax.add_patch(Rectangle((x, -LADO_LAM / 2), E_LAM * 0.92, LADO_LAM, fc=COL['cu'],
                           ec='w', lw=0.8, alpha=1.0 if i == 0 else 0.45, ls='-' if i == 0 else '--'))
ax.annotate('Láminas de Cu o Al (5 × 5 cm)\n1ª fija; las demás se agregan\nhacia la fuente',
            xy=(X_LAM1 - 0.75, -LADO_LAM / 2), xytext=(X_LAM1 + 4.0, -R_CARCASA - 7.0),
            color=COL['cu'], fontsize=10, ha='left',
            arrowprops=dict(arrowstyle='->', color=COL['cu'], lw=1))

# 5. Rayos γ: de la fuente al cristal, atravesando las láminas
for yf, yc in [(-1.6, -2.2), (-0.6, -0.8), (0.6, 0.9), (1.6, 2.2), (0.0, 0.0)]:
    ax.annotate('', xy=(X_DET + 0.3, yc), xytext=(-0.3, yf),
                arrowprops=dict(arrowstyle='-|>', color=COL['gamma'], lw=1.1, alpha=0.85))
ax.text(6.6, 1.25, 'γ', color=COL['gamma'], fontsize=18, weight='bold')

# 6. Detector: carcasa, cristal NaI(Tl) y fotomultiplicador
ax.add_patch(FancyBboxPatch((X_DET, -R_CARCASA), X_PMT_FIN - X_DET, 2 * R_CARCASA,
                            boxstyle='round,pad=0,rounding_size=0.4', fc='#2b3138', ec=COL['det'], lw=1.5))
ax.add_patch(Rectangle((X_DET + 0.15, -R_CRISTAL), L_CRISTAL, 2 * R_CRISTAL, fc=COL['cristal'], alpha=0.55,
                       ec=COL['cristal']))
ax.text(X_DET + 0.15 + L_CRISTAL / 2, 0, 'NaI(Tl)\n2" × 2"', ha='center', va='center', fontsize=10,
        color='k', weight='bold')
ax.text((X_DET + L_CRISTAL + X_PMT_FIN) / 2, 0, 'Fotomultiplicador (PMT)', ha='center', va='center',
        fontsize=10, color=COL['det'])
ax.text(X_DET + 8.5, -R_CARCASA - 0.6, 'Rexon NaI-2PX2/2, carcasa Ø 5.7 cm', ha='center', va='top',
        fontsize=9, color=COL['det'])

# 7. Electrónica: Canberra Unispec (alta tensión, amplificador, MCA) → PC con Genie-2000
xe = X_PMT_FIN + 2.5
ax.add_patch(FancyBboxPatch((xe, -1.6), 5.2, 3.2, boxstyle='round,pad=0.2', fc='#2b3138', ec='w'))
ax.text(xe + 2.6, 0, 'Canberra Unispec\nHV + amplificador\nMCA 1024 canales', ha='center', va='center',
        fontsize=9)
ax.plot([X_PMT_FIN, xe - 0.2], [0, 0], color='w', lw=1.2)
ax.add_patch(FancyBboxPatch((xe + 0.4, -6.9), 4.4, 2.6, boxstyle='round,pad=0.2', fc='#2b3138', ec='w'))
ax.text(xe + 2.6, -5.6, 'PC\nGenie-2000', ha='center', va='center', fontsize=9)
ax.annotate('', xy=(xe + 2.6, -4.1), xytext=(xe + 2.6, -1.8), arrowprops=dict(arrowstyle='->', color='w'))
ax.text(xe + 2.9, -2.95, 'USB', fontsize=8, va='center')


# 8. Cotas
def cota(x0, x1, y, texto, dy=0.35):
    ax.annotate('', xy=(x0, y), xytext=(x1, y), arrowprops=dict(arrowstyle='<->', color=COL['cota'], lw=1))
    ax.text((x0 + x1) / 2, y + dy, texto, ha='center', va='bottom', fontsize=10, color=COL['cota'])


y_cota = R_CARCASA + 6.0
cota(0, X_DET, y_cota, 'D ≈ 10 cm (caja → cara del detector)')
cota(0, X_LAM1, -R_CARCASA - 1.6, '2.5 cm', dy=-1.0)
for x in (0, X_DET):
    ax.plot([x, x], [y_cota - 0.3, R_CARCASA + 5.4], color=COL['cota'], lw=0.6, ls=':')
ax.annotate('', xy=(X_LAM1 + 1.0, -LADO_LAM / 2), xytext=(X_LAM1 + 1.0, LADO_LAM / 2),
            arrowprops=dict(arrowstyle='<->', color=COL['cota'], lw=1))
ax.text(X_LAM1 + 1.25, 0.9, '5 cm', fontsize=9, color=COL['cota'], rotation=90, va='center')

# 9. Cuadro de texto y formato
ax.text(0.01, 0.02, 'Vista desde arriba (todo apoyado sobre la mesa)\n'
        'Fine gain 0.79 · 30–45 min (t vivo) por medición\n'
        'Fuente, láminas y eje del detector a la misma altura',
        transform=ax.transAxes, va='bottom', fontsize=10,
        bbox=dict(facecolor='black', edgecolor='w', alpha=0.8))
ax.set_title('Esquema experimental: atenuación de rayos γ en Cu y Al', fontsize=14)
ax.set_xlim(-CAJA - 7, xe + 7)
ax.set_ylim(-R_CARCASA - 11.5, R_CARCASA + 8.0)
ax.set_aspect('equal')
ax.axis('off')

plt.tight_layout()
RESULTADOS.mkdir(exist_ok=True)
for ext in ('png', 'pdf'):
    fig.savefig(RESULTADOS / f'esquema_atenuacion.{ext}', dpi=200, bbox_inches='tight')
print('Guardado en', RESULTADOS / 'esquema_atenuacion.png')
