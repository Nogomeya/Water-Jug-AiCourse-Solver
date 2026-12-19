"""Opening credits. The playful button only navigates to the dashboard."""
import tkinter as tk
from pathlib import Path
from math import sin, pi
from visualization import blend

UNIVERSITY = "Beni Suef National University"
FACULTY = "Faculty of Computers and Artificial Intelligence"
SUPERVISORS = ("Dr. Noha Yahia", "Eng. Osama Mohamed")
TEAM = (
    "Abdelrahman Nagm eldin Abdelkader",
    "Hossam Hasan Gaber",
    "Hasan Ahmed Yasin",
    "Adham Ahmed Mohamed",
)
BG, CARD, WHITE = "#081425", "#122640", "#f2f8ff"
BLUE, MINT, MUTED = "#58caff", "#4be5b6", "#abc3dc"


class WelcomeScreen(tk.Canvas):
    def __init__(self, parent, enter):
        super().__init__(parent, bg=BG, highlightthickness=0, width=1, height=1)
        self.pack(fill="both", expand=True)
        self.enter = enter
        self.logo = tk.PhotoImage(file=str(Path(__file__).parent / "assets" / "bsnu.png"))
        self.busy = False
        self.timer = None
        self.configure(takefocus=True)
        for event in ("<Return>", "<space>"):
            self.bind(event, self.celebrate)
        self.bind("<Configure>", self.draw)
        self.tag_bind("award", "<ButtonRelease-1>", self.celebrate)
        self.tag_bind("award", "<Enter>", lambda e: self.configure(cursor="hand2"))
        self.tag_bind("award", "<Leave>", lambda e: self.configure(cursor=""))
        self.focus_set()

    def rounded(self, left, top, right, bottom, radius, **options):
        r = radius
        return self.create_polygon(
            left+r,top, right-r,top, right,top, right,top+r,
            right,bottom-r, right,bottom, right-r,bottom, left+r,bottom,
            left,bottom, left,bottom-r, left,top+r, left,top,
            smooth=True, splinesteps=16, **options)

    def pulse(self, frame=0):
        # Only adjust the background glow. The button caption stays fixed.
        if self.busy:
            return
        intensity = .65 + .35*sin(frame*pi/32)
        for i, layer in enumerate(self.halo, 1):
            self.itemconfigure(layer, fill=blend(BG, MINT, intensity*.032*i))
        self.timer = self.after(45, self.pulse, (frame+1) % 64)

    def stop_pulse(self):
        if self.timer is not None:
            self.after_cancel(self.timer)
            self.timer = None

    def draw(self, event):
        if self.busy:
            return
        self.stop_pulse()
        self.delete("all")
        w, h = event.width, event.height
        x = w/2
        k = min(h/730, w/1060, 1.2)
        if k < .4:
            return
        def text(offset, y, title, size, color=WHITE, weight="normal", anchor="center"):
            self.create_text(x+offset*k, h*y, text=title, anchor=anchor, fill=color,
                             font=("Helvetica", -round(size*k), weight))

        # Institutional header and the two side rails.
        # Clip the square corners visually without modifying the original seal.
        lx, ly = round(x-198*k), round(h*.119)
        self.create_image(lx, ly, image=self.logo)
        self.create_oval(lx-67, ly-66, lx+67, ly+68, outline=BG, width=30)
        self.create_oval(lx-53, ly-52, lx+53, ly+54, outline="#335779", width=2)
        text(-119,.098, UNIVERSITY, 25, WHITE, "bold", "w")
        text(-119,.146, FACULTY, 17, MUTED, anchor="w")
        for sign in (-1, 1):
            self.create_line(x+sign*296*k, h*.12, x+sign*476*k, h*.12, fill="#284561", width=2)
            self.create_oval(x+sign*296*k-3, h*.12-3, x+sign*296*k+3, h*.12+3, fill=BLUE, outline="")
        text(0,.245,"ARTIFICIAL INTELLIGENCE     /     COURSE PROJECT  07",15,BLUE,"bold")
        text(0,.321,"Water Jug Studio",56,WHITE,"bold")
        text(0,.39,"Breadth-First Search    •    Depth-First Search",18,MUTED)
        text(0,.48,"UNDER THE SUPERVISION OF",14,BLUE,"bold")
        text(-142,.527,SUPERVISORS[0],22,WHITE,"bold")
        text(142,.527,SUPERVISORS[1],22,WHITE,"bold")
        self.create_line(x,h*.509,x,h*.544,fill="#406382",width=2)
        text(0,.606,"DEVELOPED BY",14,BLUE,"bold")
        for i, name in enumerate(TEAM):
            dx = (i-1.5)*239
            cx = x+dx*k
            self.rounded(cx-114*k,h*.641,cx+114*k,h*.76,15*k,
                                  fill=CARD,outline="#234563")
            self.create_line(cx-18*k,h*.642,cx+18*k,h*.642,fill=MINT,width=3)
            first, rest = name.split(" ", 1)
            text(dx,.682,first,17,WHITE,"bold")
            text(dx,.722,rest,16,MUTED)
        cy, half, height = h*.858, 205*k, 28*k
        self.halo = []
        for margin in range(16, 0, -2):
            gap = margin*k
            layer = self.rounded(x-half-gap, cy-height-gap, x+half+gap,
                                 cy+height+gap, 17*k+gap, fill=BG, outline="")
            self.halo.append(layer)
        self.rounded(x-half,cy-height,x+half,cy+height,17*k,
                     fill=MINT, outline="", tags="award")
        self.create_text(x,cy,text="Award Full Marks to Continue  →",
                         font=("Helvetica",-round(19*k),"bold"),fill=BG,tags="award")
        self.pulse()
        text(0,.933,"This decision is irreversible.  (Just kidding.)",14,MUTED)
        self.w, self.h, self.scale = w, h, k

    def celebrate(self, event=None):
        if self.busy or not hasattr(self, "w"):
            return
        self.busy = True
        self.stop_pulse()
        self.configure(cursor="")
        self.delete("all")
        x, y = self.w/2, self.h/2
        self.create_text(x,y-22,text="Full Marks Granted Successfully!",fill=MINT,
                         font=("Helvetica",-round(36*self.scale),"bold"))
        self.create_text(x,y+30,text="Thank you for your wise decision.",fill=WHITE,
                         font=("Helvetica",-round(20*self.scale)))
        self.confetti(0)

    def confetti(self, frame):
        if frame == 50:
            self.enter()
            return
        self.delete("spark")
        for i in range(62):
            t = frame/50
            x = self.w*((i*37%101)/101 + .022*sin(2*pi*t+i))
            y = self.h*(t*(1.2+(i%4)*.14) - (i%11)*.052)
            if .39*self.h < y < .61*self.h and .14*self.w < x < .86*self.w:
                continue
            self.create_line(x,y,x+5*sin(i+frame*.22),y+8,fill=(MINT,BLUE,"#ffc957",WHITE)[i%4],
                             width=3,tags="spark")
        self.after(30, self.confetti, frame+1)
