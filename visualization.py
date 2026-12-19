"""Draw shaded glass cylinders on a Tk canvas. Amounts may be fractional during playback."""
from math import sin, pi


def blend(a, b, t):
    return "#" + "".join(f"{round(int(a[i:i+2],16)*(1-t)+int(b[i:i+2],16)*t):02x}"
                         for i in (1, 3, 5))


def draw_jugs(c, amounts, capacities, target, theme, moving=False):
    c.delete("all")
    w, h = c.winfo_width(), c.winfo_height()
    if w < 80 or h < 100:
        return
    r = min(w*.122, h*.245)
    rim = r*.21
    base = h-43-rim
    height = base-18-rim
    ink, muted, bg = theme["text"], theme["muted"], theme["card"]
    for i, x in enumerate((w*.26, w*.74)):
        cap, amount = capacities[i], amounts[i]
        top = base-height*(.62+.38*cap/max(capacities))
        left, right = x-r, x+r
        hit = not moving and amount == target
        edge = theme["green"] if hit else theme["accent"]
        glass = blend(bg, edge, .12)
        outline = blend(bg, edge, .58)

        def oval(y, color, border="", inset=0):
            c.create_oval(left+inset, y-rim, right-inset, y+rim,
                          fill=color, outline=border, width=1.5)

        c.create_oval(left-8, base-rim*.4, right+8, base+rim*1.5,
                      fill=blend(bg, "#000000", .14), outline="")
        oval(base, glass, outline)
        c.create_rectangle(left, top, right, base, fill=glass, outline="")
        oval(top, blend(bg, edge, .19), outline)
        if amount > 0:
            surface = base-(base-top)*amount/cap
            deep = "#05846f" if hit else "#1455b5"
            bright = "#30e3a1" if hit else "#28bffa"
            oval(base, blend(deep, bright, .42), "", 2)
            for k in range(40):
                a = left+2+(2*r-4)*k/40
                b = left+2+(2*r-4)*(k+1)/40
                shade = blend(deep, bright, .12+.87*sin(pi*(k+.5)/40)**1.6)
                c.create_rectangle(a, surface, b+0.5, base, fill=shade, outline="")
            oval(surface, blend(bright, "#ffffff", .29), bright, 2)
        for pos in (left, right):
            c.create_line(pos, top, pos, base, fill=outline, width=2)
        oval(top, "", outline)
        c.create_line(left+r*.19, top+rim, left+r*.19, base-rim*.5,
                      fill=blend(bg, "#c8efff", .7), width=max(2, r*.06), capstyle="round")
        # External scale is a visual guide only. The solver uses unmarked jugs.
        stride = max(1, (cap+4)//5)
        for level in range(0, cap, stride):
            y = base-(base-top)*level/cap
            c.create_line(right+3, y, right+9, y, fill=muted)
            if height > 145:
                c.create_text(right+13, y, anchor="w", text=str(level), fill=muted,
                              font=("Helvetica", 9))
        if 0 < target <= cap:
            y = base-(base-top)*target/cap
            c.create_line(left-6, y, right+6, y, dash=(4, 4), fill=theme["goal"], width=2)
        label = "AB"[i]
        value = f"{amount:.1f}" if moving else str(amount)
        c.create_text(x, h-18, text=f"{label}    {value} / {cap} L",
                      fill=edge if hit else ink, font=("Helvetica", 12, "bold"))
