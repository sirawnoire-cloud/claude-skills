"""Effekseer effects written as plain values: node(...) makes one layer, save(...) writes a project (.efkproj) that efk.sh turns into a playable .efkefc.
Units: the game's (1 = one cell or metre), 60 frames a second, degrees. A pair (low, high) = a random value between them.
Lying or turned layers need bill=FIXED; node() sets it by itself as soon as `rot` is given."""
import os
import sys
from xml.etree import ElementTree

FACING, UPRIGHT, FIXED, TURNING, ALONG = 0, 1, 2, 3, 4   # looks at the camera | stands upright and turns to it | as placed | facing, but spins with rot z | along its flight
FLAT = dict(p=(-90, 0, 0))                                # on the floor, the top of the picture away from the camera
def rv(v):  # value or (min,max)
    a,b=(v if isinstance(v,tuple) else (v,v)); return f'<Center>{(a+b)/2:g}</Center><Max>{b:g}</Max><Min>{a:g}</Min>'
def v3r(p): return ''.join(f'<{k}>{rv(v)}</{k}>' for k,v in zip('XYZ',p))
def v2r(p): return ''.join(f'<{k}>{rv(v)}</{k}>' for k,v in zip('XY',p))
def v3(p): return ''.join(f'<{k}>{v:g}</{k}>' for k,v in zip('XYZ',p))
def rgba(c): return ''.join(f'<{k}>{int(v)}</{k}>' for k,v in zip('RGBA',c))
def crgba(c): return ''.join(f'<{k}>{rv(v)}</{k}>' for k,v in zip('RGBA',c))
def motion(tag,name,d):
    """d: list = fixed; dict(p,v,a) = moving; dict(s,e,i,o) = eased from s to e"""
    if d is None: return ''
    if isinstance(d,(list,)): return f'<{tag}><Type>0</Type><Fixed><{name}>{v3(d)}</{name}></Fixed></{tag}>'
    if 's' in d: return f'<{tag}><Type>2</Type><Easing><Start>{v3r(d["s"])}</Start><End>{v3r(d["e"])}</End><StartSpeed>{d.get("i",0)}</StartSpeed><EndSpeed>{d.get("o",0)}</EndSpeed></Easing></{tag}>'
    z=(0,0,0); return f'<{tag}><Type>1</Type><PVA><{name}>{v3r(d.get("p",z))}</{name}><Velocity>{v3r(d.get("v",z))}</Velocity><Acceleration>{v3r(d.get("a",z))}</Acceleration></PVA></{tag}>'
def node(name,tex=None,n=1,every=1,at=0,life=60,loc=None,rot=None,scale=None,add=True,fin=0,fout=0,color=(255,255,255,255),bill=None,quad=None,uv='',ring=None,circle=None,kids='',wrap=1,ztest=True):
    """One layer. tex: T/NAME.png beside the project | n, every: how many, frames between two | at: starts at this frame | life | loc, rot, scale: [x,y,z] fixed, dict(p,v,a) place, speed
    and pull a frame, dict(s,e,i,o) from s to e (o=-30: fast, then slow; i=-20: slow, then fast) | add: light (True) or paint (False) | fin, fout: frames to come and go | color r,g,b,a
    quad=(left,right,foot,top): (-.5,.5,0,1) stands on its foot | uv: fixuv() or scroll() | ring=dict(out=,in=(radius,height) or dict(s,e,o),alpha=(outer,middle,inner)) | circle=(radius,'any'|'order')"""
    if bill is None: bill=FIXED if rot is not None else FACING
    c=f'<CommonValues><MaxGeneration><Value>{n}</Value></MaxGeneration><Life>{rv(life)}</Life><Generation><GenerationTime>{rv(every)}</GenerationTime><GenerationTimeOffset>{rv(at)}</GenerationTimeOffset></Generation></CommonValues>'
    g=''
    if circle: r,lo=circle; g=f'<GenerationLocationValues><EffectsRotation>{"True" if lo=="turn" else "False"}</EffectsRotation><Type>3</Type><Circle><Division>{n}</Division><Radius>{rv(r)}</Radius><AxisDirection>1</AxisDirection><AngleEnd>{rv(360)}</AngleEnd><Type>{1 if lo in("order","turn") else 0}</Type></Circle></GenerationLocationValues>'
    fi=f'<FadeInType>1</FadeInType><FadeIn><Frame>{fin}</Frame></FadeIn>' if fin else ''
    fo=f'<FadeOutType>1</FadeOutType><FadeOut><Frame>{fout}</Frame></FadeOut>' if fout else ''
    R=f'<RendererCommonValues><ColorTexture>T/{tex}.png</ColorTexture><Wrap>{wrap}</Wrap><AlphaBlend>{2 if add else 1}</AlphaBlend><ZTest>{ztest}</ZTest>{fi}{fo}{uv}</RendererCommonValues>' if tex else ''
    if not tex: D='<DrawingValues><Type>0</Type></DrawingValues>'
    elif ring:
        def L(k,q): 
            return f'<{k}>2</{k}><{k}_Easing><Start>{v2r(q["s"])}</Start><End>{v2r(q["e"])}</End><StartSpeed>{q.get("i",0)}</StartSpeed><EndSpeed>{q.get("o",0)}</EndSpeed></{k}_Easing>' if isinstance(q,dict) else f'<{k}>0</{k}><{k}_Fixed><Location><X>{q[0]}</X><Y>{q[1]}</Y></Location></{k}_Fixed>'
        A=color[3]; oa,ca,ia=ring.get('alpha',(1,1,1)); col=lambda k,al:f'<{k}_Fixed>{rgba((*color[:3],A*al))}</{k}_Fixed>'
        D=f'<DrawingValues><Type>4</Type><Ring><VertexCount>48</VertexCount><Billboard>2</Billboard>{L("Outer",ring["out"])}{L("Inner",ring["in"])}{col("OuterColor",oa)}{col("CenterColor",ca)}{col("InnerColor",ia)}</Ring></DrawingValues>'
    else:
        C=f'<ColorAll><Type>1</Type><Random>{crgba(color)}</Random></ColorAll>' if any(isinstance(k,tuple) for k in color) else f'<ColorAll><Type>0</Type><Fixed>{rgba(color)}</Fixed></ColorAll>'   # beside the sprite, not in it: the old place is ignored without a word
        q=''
        if quad: x0,x1,y0,y1=quad; q='<Position>1</Position>'+''.join(f'<Position_Fixed_{k}><X>{a}</X><Y>{b}</Y></Position_Fixed_{k}>' for k,a,b in(('LL',x0,y0),('LR',x1,y0),('UL',x0,y1),('UR',x1,y1)))
        D=f'<DrawingValues><Type>2</Type><Sprite><Billboard>{bill}</Billboard>{q}</Sprite>{C}</DrawingValues>'
    return f'<Node>{c}{motion("LocationValues","Location",loc)}{motion("RotationValues","Rotation",rot)}{motion("ScalingValues","Scale",scale)}{g}{R}{D}<Name>{name}</Name><Children>{kids}</Children></Node>'
def fixuv(x,y,w,h): return f'<UV>1</UV><UVFixed><Start><X>{x}</X><Y>{y}</Y></Start><Size><X>{w}</X><Y>{h}</Y></Size></UVFixed>'
def scroll(w,h,sx,sy,x=0,y=0): return f'<UV>3</UV><UVScroll><Start>{v2r((x,y))}</Start><Size>{v2r((w,h))}</Size><Speed>{v2r((sx,sy))}</Speed></UVScroll>'
def project(nodes,end):
    # all layers hang under one that lives as long as the effect: what starts late must still have a living parent
    return f'<?xml version="1.0" encoding="utf-8"?>\n<EffekseerProject><Root><Name>Root</Name><Children>{node("all",life=end,kids="".join(nodes))}</Children></Root><ToolVersion>1.80.8</ToolVersion><Version>3</Version><StartFrame>0</StartFrame><EndFrame>{end}</EndFrame><IsLoop>False</IsLoop></EffekseerProject>'
def save(path,nodes,end):
    text=project(nodes,end); ElementTree.fromstring(text)
    os.makedirs(os.path.dirname(os.path.abspath(path)),exist_ok=True)
    with open(path,'w',encoding='utf-8') as f: f.write(text)
    print('PROJECT',os.path.abspath(path))
def missing(path):
    """Pictures a project names that are not there: Effekseer draws those layers as white squares without a word."""
    here=os.path.dirname(os.path.abspath(path)); names={e.text for e in ElementTree.parse(path).iter() if e.tag.endswith('Texture') and e.text}
    return sorted(n for n in names if not os.path.exists(os.path.join(here,n)))
if __name__=='__main__':
    gone=[f'{p}: {n}' for p in sys.argv[1:] for n in missing(p)]
    for g in gone: print('FAIL  picture not found:',g)
    sys.exit(1 if gone else 0)
