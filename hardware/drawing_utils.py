"""Reconstructed functional schematic; unknown physical nets stay explicit."""
from pathlib import Path
from html import escape
import csv
import json
import textwrap

OUT=Path(__file__).resolve().parent
obs=json.loads((OUT/'live-observation.json').read_text(encoding='utf-8'))
V=obs['cloud']
BLUE='#175d9b'; AMBER='#b77900'; GRAY='#475569'; INK='#182536'; GREEN='#087f68'; PURPLE='#7956a4'

def text(x,y,s,size=23,color=INK,bold=False,anchor='start'):
    lines=s.split('\n')
    return '<text x="%s" y="%s" fill="%s" font-family="Arial,sans-serif" font-size="%s" font-weight="%s" text-anchor="%s">'%(x,y,color,size,700 if bold else 400,anchor)+''.join('<tspan x="%s" dy="%s">%s</tspan>'%(x,0 if i==0 else size*1.3,escape(line)) for i,line in enumerate(lines))+'</text>'
def box(x,y,w,h,fill='#f7fafc',stroke='#c7d4df',radius=9):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{fill}" stroke="{stroke}" stroke-width="2"/>'
def wire(points,color=BLUE,dashed=False,width=3,arrow=False):
    return '<polyline points="'+ ' '.join(f'{x},{y}' for x,y in points)+'" fill="none" stroke="'+color+'" stroke-width="'+str(width)+'"'+(' stroke-dasharray="9 6"' if dashed else '')+(' marker-end="url(#arrow)"' if arrow else '')+'/>'
def dot(x,y,color=BLUE): return f'<circle cx="{x}" cy="{y}" r="4" fill="white" stroke="{color}" stroke-width="2"/>'
def ground(x,y,color=GRAY):
    return wire([(x,y),(x,y+12)],color)+wire([(x-16,y+12),(x+16,y+12)],color)+wire([(x-10,y+19),(x+10,y+19)],color)+wire([(x-4,y+26),(x+4,y+26)],color)
def start(title,subtitle,page):
    return ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 1100"><defs><marker id="arrow" markerWidth="9" markerHeight="9" refX="7" refY="3" orient="auto"><path d="M0,0 L0,6 L8,3 z" fill="'+BLUE+'"/></marker></defs><rect width="1600" height="1100" fill="white"/>',text(65,61,title,36,bold=True),text(65,103,subtitle,21,GRAY),wire([(65,125),(1535,125)],'#cbd5e1',width=1),text(65,1074,'ESP32 + MQ-3 + LCD + Blynk  |  Đối chiếu ngày 18/11/2026  |  Bản tái dựng có đánh dấu phần chưa xác minh',16,GRAY),text(1535,1074,f'{page}/3',18,GRAY,anchor='end')]
def finish(parts): return ''.join(parts)+'</svg>'

