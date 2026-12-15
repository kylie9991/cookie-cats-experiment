from pathlib import Path
import csv
root=Path(__file__).parent
rows=lambda name:list(csv.DictReader((root/name).open(encoding='utf-8-sig')))
def start(title,subtitle,color,h):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" width="960" height="{h}" viewBox="0 0 960 {h}"><rect width="100%" height="100%" fill="#f3f6fa" rx="18"/><rect width="100%" height="95" fill="{color}"/><g font-family="Arial, sans-serif"><text x="32" y="41" font-weight="bold" font-size="25" fill="white">{title}</text><text x="32" y="72" font-size="16" fill="white">{subtitle}</text>']
def label(x,y,t,col='#193349',size=16):
    svg.append(f'<text x="{x}" y="{y}" fill="{col}" font-size="{size}">{t}</text>')
def rect(x,y,w,h,color):
    svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}" rx="4"/>')
def save():
    (root/'report.svg').write_text('\n'.join(svg+['</g></svg>']),encoding='utf8')
svg=start('Cookie Cats    /    Изменение удержания','Барьер на уровне 40 вместо 30. Разница долей в процентных пунктах и 95% бутстрэп-интервалы.','#362861',410)
x=lambda v:635+300*v
for v in [-1.5,-1,-.5,0,.5]:
    rect(x(v),130,2,188,'#28394d' if v==0 else '#d3deeb')
    label(x(v)-10,344,str(v))
for i,r in enumerate(rows('retention.csv')):
    y=180+95*i
    lo,hi,mid=[float(r[k]) for k in ('low_pp','high_pp','diff_pp')]
    col=['#7b70bd','#b13d4c'][i]
    label(32,y+5,'День '+r['day'],size=19)
    rect(x(lo),y-3,x(hi)-x(lo),6,col)
    svg.append(f'<circle cx="{x(mid)}" cy="{y}" r="9" fill="{col}"/>')
    label(818,y+5,f'{mid:+.2f} п. п.',col,19)
label(32,385,'На седьмой день весь интервал ниже нуля. Перед решением нужно проверить распределение игроков.')
save()

