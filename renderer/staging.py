"""Small, self-contained, beat-driven character and prop scenes."""
from math import pi, sin
import re

from PIL import Image, ImageDraw, ImageOps

from timeline import ease

GOLD = "#ffcf70"
INK = "#070b15"
COUNTS = dict(fill=0, cash=0, ask=0, offer=2, refuse=2, call=3, agree=3,
              blink=1, shock=1)


def colors(bands):
    if (not isinstance(bands, list) or not 1 <= len(bands) <= 5 or
            not all(isinstance(v, str) and re.fullmatch(r"#[0-9a-fA-F]{6}", v) for v in bands)):
        raise ValueError("Use one to five #RRGGBB colors per actor")
    return bands


def parse(value, actors):
    from storyboard import fields, label
    fields(value, {"action", "cast", "label"}, {"action", "label"})
    action = label(value["action"])
    ids = value.get("cast", [])
    if (action not in COUNTS or not isinstance(ids, list) or len(ids) != COUNTS[action]
            or any(not isinstance(k, str) or k not in actors for k in ids)
            or len(set(ids)) != len(ids)):
        raise ValueError("Check action, role count and distinct actor IDs")
    return action, ids, label(value["label"], 26)


def draw_stage(scene, pic, text, scale, state, beat):
    (action, ids, caption), age, left = state
    s = scale
    u = age/(age+left)
    draw = ImageDraw.Draw(pic)

    def box(x, y, w, h, fill, edge=INK):
        draw.rounded_rectangle((x*s, y*s, (x+w)*s, (y+h)*s), 5*s, fill, edge, 2*s)

    def line(a, b, color=GOLD, width=2):
        draw.line([tuple(round(z*s) for z in p) for p in (a,b)], color, width*s)

    def ball(key, x, y, radius, mood, side=0, phone=False):
        name, icon = scene.actors[key]
        r = radius*s
        d = 2*r
        art = Image.new("RGB", (d,d))
        pen = ImageDraw.Draw(art)
        palette = scene.bands.get(key, ["#307aa3", "#145071"])
        for j, color in enumerate(palette):
            pen.rectangle((0, j*d//len(palette), d, (j+1)*d//len(palette)), color)
        if icon:
            flag = ImageOps.fit(icon, (d,d))
            art.paste(flag, mask=flag)
        mask = Image.new("L", (d,d))
        ImageDraw.Draw(mask).ellipse((0,0,d-1,d-1), fill=255)
        x0, y0 = x*s-r, y*s-r
        pic.paste(art, (x0,y0), mask)
        draw.ellipse((x0,y0,x0+d,y0+d), outline=INK, width=3*s)
        for sign in (-1, 1):
            cx = x*s+round((.31*sign+.14*side)*r)
            cy = y*s
            a = round(.21*r)
            h = round((.35 if mood=="shock" else .25)*r)
            if mood == "blink" and .22 < u < .70:
                draw.line((cx-a,cy,cx+a,cy), INK, 4*s)
            elif mood == "happy":
                draw.arc((cx-a,cy-a,cx+a,cy+a), 180, 360, INK, 4*s)
            else:
                draw.ellipse((cx-a,cy-h,cx+a,cy+h), "white", INK, 2*s)
                if mood == "angry":
                    draw.line((cx-sign*a,cy,cx+sign*a,cy-h), INK, 4*s)
        if phone:
            k = side or 1
            px = x+k*radius
            line((px,y-13),(px,y+13), "#fd4354",7)
            for dy in [-13,13]:
                line((px-k*7,y+dy),(px+k*2,y+dy), "#ff5264",8)
        text(x, y+radius+2, name, 15, "#e1ecff", 118, "mt")

    if not ids:
        box(73,735,172,88,"#183447","#608db4")
        level = float(ease(u)) if action=="fill" else 1.
        for j in range(8):
            box(83+19*j,755,16,45,"#36ed9b" if j < 8*level else "#102238")
        if action!="fill":
            for j in (2,1,0):
                p = float(ease((u-.16*j)/.58)) if action=="cash" else 1.
                if not p:
                    continue
                x = round(218+p*(122-37*j))
                y = round(760+p*(24*j-30))
                box(x,y,105,52,"#207551","#97e89d")
                text(x+52,y+10,"¥" if scene.unit.startswith(("元","CNY")) else "$",26,"#fbffe4",87,"mt")
        text(270,842,caption,27,GOLD,492,"mt")
        return

    if len(ids)==1:
        ball(ids[0],270,766,48,action)
        text(270,844,caption,26,GOLD,490,"mt")
        return

    trio = len(ids)==3
    call = action=="call"
    agreement = action=="agree"
    y = 817 if trio else 786
    if trio:
        ball(ids[2],270,735,33,"happy" if agreement else "watch",phone=call)
    if call:
        for side in (-1,1):
            for j in range(25):
                x = 270+side*6*j
                yy = round(789+j*1.1)
                h = round(3+13*sin(j*1.2-beat*5)**2*(.5+.5*sin(beat*6-j*.16)))
                line((x,yy-h),(x,yy+h),GOLD,3)
        text(270,848,caption,19,GOLD,196,"mt")
    else:
        move = float(ease(min(1., u*1.65)))
        x = 270 if trio else round(217+106*(move if action=="offer" else 1-move))
        line((120,y),(420,y), "#45e39e" if agreement else GOLD)
        box(x-77,y-24,154,48,"#fff1cb")
        text(x,y-12,caption,22,INK,144,"mt")
        if agreement:
            draw.ellipse((322*s,820*s,361*s,859*s),fill="#048754",outline="white",width=2*s)
            line((331,838),(339,846),"white",4)
            line((339,846),(352,832),"white",4)
    for i,x in enumerate((78,462)):
        mood = "happy" if agreement else "angry" if action=="refuse" and i else "watch"
        ball(ids[i],x,y,42,mood,1-2*i,call)
