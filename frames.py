#!/usr/bin/env python3
"""frames — fábrica de "frames de terminal" para el libro Claude Code sin Misterio.

Genera capturas simuladas FIELES (misma estética que las reales) para los pasos que
faltaban y que no se pueden capturar en vivo: el `cd`, el hook exitoso, dónde vive una
skill. Se renderiza cada frame como una página HTML full-bleed → PDF (Edge) → PNG (fitz),
al ancho de la mancha del libro. Reutiliza el motor impact-pdf.

Uso:  python3 frames.py           # genera los PNG en ../Assets/
Salida: ../Assets/frame_cd.png, frame_hook.png, frame_skill.png
"""
import os
import sys
from pathlib import Path

TOOLS = Path(os.getenv('IMPACT_PDF_PATH', str(Path.home() / '.claude' / 'skills' / 'impact-pdf')))
sys.path.insert(0, str(TOOLS))
from render import render   # noqa: E402
import fitz                 # noqa: E402

HERE = Path(__file__).resolve().parent
ASSETS = HERE.parent / 'Assets'

# Paleta terminal (fiel a las capturas reales de Windows Terminal)
BG = '#0C0C14'; FG = '#E8E6EF'; DIM = '#9A93AC'; GOLD = '#E1A12C'; GREEN = '#5FD38A'
BLUE = '#8AB4F8'; RED = '#F08672'

HEAD = '''<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap" rel="stylesheet">
<style>
  @page {{ size: {w}in {h}in; margin: 0; }}
  * {{ margin:0; box-sizing:border-box; }}
  html,body {{ background:{bg}; }}
  .term {{ width:{w}in; height:{h}in; background:{bg}; color:{fg}; padding:16px 20px;
    font-family:"JetBrains Mono",ui-monospace,"Courier New",monospace; font-size:12.5pt; line-height:1.55; }}
  .g{{color:%s}} .dim{{color:%s}} .grn{{color:%s}} .blu{{color:%s}} .red{{color:%s}} .b{{font-weight:700}}
  .cur{{color:%s}}
  .box {{ border:1px solid %s; border-radius:6px; padding:2px 9px; display:inline-block; }}
</style></head><body>''' % (GOLD, DIM, GREEN, BLUE, RED, GOLD, GOLD)

FRAMES = {
    # id : (width_in, height_in, inner_html)
    'frame_cd': (6.6, 1.7,
        '<div class="term">'
        '<div><span class="dim">C:\\Users\\julia&gt;</span> cd mi-taller</div>'
        '<div><span class="dim">C:\\Users\\julia\\mi-taller&gt;</span> <span class="cur">▍</span></div>'
        '<div style="margin-top:10px;color:%s;font-size:10.5pt">&#8593; el prompt cambió: ahora la ruta incluye <span class="b" style="color:%s">\\mi-taller</span> — estás dentro.</div>'
        '</div>' % (DIM, FG)),

    'frame_hook': (6.6, 2.0,
        '<div class="term">'
        '<div><span class="dim">C:\\Users\\julia\\mi-taller&gt;</span> type registro.txt</div>'
        '<div class="grn">2026-07-24 09:14  tarea terminada</div>'
        '<div class="grn">2026-07-24 11:02  tarea terminada</div>'
        '<div style="margin-top:12px;color:%s;font-size:10.5pt">El hook escribió una línea con la fecha cada vez, solo. '
        'Así se comprueba: el rastro está ahí, sin que nadie se acordara.</div>'
        '</div>' % DIM),

    'frame_skill': (6.6, 2.35,
        '<div class="term">'
        '<div><span class="g">▸</span> conviértelo en una skill para el informe del viernes</div>'
        '<div class="dim">Claude — Creé la skill <span class="b" style="color:%s">informe-viernes</span>.</div>'
        '<div class="grn">✓ .claude/skills/informe-viernes/SKILL.md</div>'
        '<div class="dim">La próxima vez, describe la tarea con tus palabras y la reconozco sola.</div>'
        '<div style="margin-top:12px;color:%s;font-size:10.5pt">Dónde vive: en la carpeta <span class="b" style="color:%s">.claude/skills/</span> de tu proyecto. '
        '¿Quieres verla? Pídele “muéstrame dónde la guardaste”.</div>'
        '</div>' % (FG, DIM, FG)),

    'frame_cd_en': (6.6, 1.7,
        '<div class="term">'
        '<div><span class="dim">C:\\Users\\julia&gt;</span> cd my-workshop</div>'
        '<div><span class="dim">C:\\Users\\julia\\my-workshop&gt;</span> <span class="cur">▍</span></div>'
        '<div style="margin-top:10px;color:%s;font-size:10.5pt">&#8593; the prompt changed: the path now includes <span class="b" style="color:%s">\\my-workshop</span> — you\'re inside.</div>'
        '</div>' % (DIM, FG)),

    'frame_hook_en': (6.6, 2.0,
        '<div class="term">'
        '<div><span class="dim">C:\\Users\\julia\\my-workshop&gt;</span> type log.txt</div>'
        '<div class="grn">2026-07-24 09:14  task finished</div>'
        '<div class="grn">2026-07-24 11:02  task finished</div>'
        '<div style="margin-top:12px;color:%s;font-size:10.5pt">The hook wrote a dated line every time, on its own. '
        'That\'s how you check it: the trace is there, without anyone remembering.</div>'
        '</div>' % DIM),

    'frame_skill_en': (6.6, 2.35,
        '<div class="term">'
        '<div><span class="g">▸</span> turn this into a skill for the friday report</div>'
        '<div class="dim">Claude — Created the skill <span class="b" style="color:%s">friday-report</span>.</div>'
        '<div class="grn">✓ .claude/skills/friday-report/SKILL.md</div>'
        '<div class="dim">Next time, describe the task in your words and I\'ll recognize it.</div>'
        '<div style="margin-top:12px;color:%s;font-size:10.5pt">Where it lives: in your project\'s <span class="b" style="color:%s">.claude/skills/</span> folder. '
        'Want to see it? Ask “show me where you saved it”.</div>'
        '</div>' % (FG, DIM, FG)),
}


def build():
    ASSETS.mkdir(exist_ok=True)
    tmp = HERE / '_frame.html'
    out = []
    for fid, (w, h, inner) in FRAMES.items():
        html = HEAD.format(w=w, h=h, bg=BG, fg=FG) + inner + '</body></html>'
        tmp.write_text(html, encoding='utf-8')
        pdf = HERE / '_frame.pdf'
        render(tmp, pdf)
        doc = fitz.open(str(pdf))
        doc[0].get_pixmap(dpi=200).save(str(ASSETS / f'{fid}.png'))
        doc.close()
        out.append(f'{fid}.png ({w}x{h}in)')
    tmp.unlink(missing_ok=True)
    (HERE / '_frame.pdf').unlink(missing_ok=True)
    print('OK frames ->', ASSETS)
    for o in out:
        print('  ', o)


if __name__ == '__main__':
    build()
