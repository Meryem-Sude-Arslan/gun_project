"""tkinter arayüzü, genetik algoritma döngüsü ve animasyon."""
import random
import tkinter as tk
from tkinter import ttk

from gun_project.problem import TOOLS, TOOL_COL, make_problem
from gun_project.algoritma import evaluate, ox, mutate

CW, CH = 760, 480        # animasyon alanı
CHART_H = 130
BW, BH = 76, 34          # parça kutusu


class App:
    def __init__(self, root):
        self.root = root
        root.title("Genetik Algoritma - Söküm / Takım Simülasyonu")
        self.vars = {}
        self.P = None
        self.ga = None
        self.ga_running = False
        self.detail = None
        self.segs = []
        self.T = 0.0
        self.t = 0.0
        self.playing = False

        left = ttk.Frame(root)
        left.pack(side="left", fill="y", padx=8, pady=8)
        right = ttk.Frame(root)
        right.pack(side="left", fill="both", padx=4, pady=8)

        # ---- ayarlar (2 sekme)
        nb = ttk.Notebook(left)
        nb.pack(fill="x")
        t1, t2 = ttk.Frame(nb), ttk.Frame(nb)
        nb.add(t1, text="Problem")
        nb.add(t2, text="Algoritma ayarları")
        self.slider(t1, "n", "Parça sayısı", 10, 15, 1, 12,
                    "Düzenekte kaç parça olduğu (10-15).")
        self.slider(t1, "seed", "Problem numarası", 1, 99, 1, 7,
                    "Değiştirirsen farklı bir düzenek (farklı süreler ve engeller) oluşur.")
        self.slider(t1, "pen", "Alet değiştirme cezası (sn)", 0, 10, 0.5, 3,
                    "Bir işten diğerine geçerken alet değişiyorsa kaç saniye kaybedilir. "
                    "Büyütürsen aynı aletli işleri art arda yapmak daha önemli olur.")
        self.slider(t2, "pop", "Popülasyon (aynı anda denenen sıra sayısı)", 10, 400, 10, 100,
                    "Her turda kaç farklı sıra deneneceği. Büyük = daha iyi arar ama yavaş.")
        self.slider(t2, "gens", "Nesil / iterasyon sayısı", 10, 1000, 10, 200,
                    "Kaç tur tekrar edileceği. Büyük = daha uzun arar, genelde daha iyi sonuç.")
        self.slider(t2, "cx", "Çaprazlama oranı", 0, 1, 0.05, 0.85,
                    "İyi iki sıranın birbirine karıştırılma olasılığı (çalışırken değiştirilebilir).")
        self.slider(t2, "mut", "Mutasyon oranı", 0, 1, 0.01, 0.15,
                    "Sıralarda rastgele küçük değişiklik yapma olasılığı. 0 olursa algoritma "
                    "çabuk takılır (çalışırken değiştirilebilir).")
        self.slider(t2, "el", "Elit sayısı", 0, 10, 1, 2,
                    "En iyi kaç sıranın aynen bir sonraki tura geçeceği.")
        self.slider(t2, "tk", "Turnuva büyüklüğü", 2, 10, 1, 3,
                    "Seçilimde kaç sıra yarıştırılıp en iyisinin alınacağı.")

        # ---- sol alt: bulunan en iyi sıra listesi
        tk.Label(left, text="En iyi bulunan sıra (animasyonda sıradaki işlem seçilir):",
                 anchor="w", font=("Arial", 9), wraplength=300, justify="left").pack(fill="x", pady=(8, 0))
        lf = ttk.Frame(left)
        lf.pack(fill="both", expand=True)
        self.lb = tk.Listbox(lf, height=9, width=44, font=("Courier", 8), exportselection=False)
        sb = ttk.Scrollbar(lf, command=self.lb.yview)
        self.lb.config(yscrollcommand=sb.set)
        self.lb.pack(side="left", fill="both", expand=True)
        sb.pack(side="left", fill="y")

        # ---- sağ üst: 3 adım düğmesi + hız
        bf = ttk.Frame(right)
        bf.pack(fill="x", pady=(0, 4))
        self.b1 = ttk.Button(bf, text="① Problemi oluştur", command=self.new_problem)
        self.b2 = ttk.Button(bf, text="② Optimize et (başlat / durdur)", command=self.toggle_ga)
        self.b3 = ttk.Button(bf, text="③ Animasyonu oynat / duraklat", command=self.toggle_play)
        self.b4 = ttk.Button(bf, text="⟲ Başa sar", command=self.rewind)
        for b in (self.b1, self.b2, self.b3, self.b4):
            b.pack(side="left", padx=2)
        self.vars["speed"] = tk.DoubleVar(value=5)
        tk.Scale(bf, label="Animasyon hızı (x)", from_=1, to=20, resolution=1, orient="horizontal",
                 variable=self.vars["speed"], length=140, font=("Arial", 8)).pack(side="right")
        self.status = tk.Label(right, text="", justify="left", wraplength=CW, fg="#222",
                               font=("Arial", 10, "bold"), anchor="w", height=2)
        self.status.pack(fill="x")

        # ---- sağ: animasyon + grafik
        self.cv = tk.Canvas(right, width=CW, height=CH, bg="white", highlightthickness=1,
                            highlightbackground="#999")
        self.cv.pack()
        self.chart = tk.Canvas(right, width=CW, height=CHART_H, bg="white", highlightthickness=1,
                               highlightbackground="#999")
        self.chart.pack(pady=(6, 0))

        self.new_problem()

    # ---------- yardımcılar
    def slider(self, parent, key, label, lo, hi, res, default, hint):
        f = ttk.Frame(parent)
        f.pack(fill="x", pady=2, padx=4)
        v = tk.DoubleVar(value=default)
        self.vars[key] = v
        tk.Scale(f, label=label, from_=lo, to=hi, resolution=res, orient="horizontal",
                 variable=v, length=300, font=("Arial", 9)).pack(fill="x")
        tk.Label(f, text=hint, fg="#555", wraplength=300, justify="left",
                 font=("Arial", 8)).pack(anchor="w")

    def g(self, k):
        v = self.vars[k].get()
        return int(v) if float(v).is_integer() and k != "pen" else v

    def say(self, txt):
        self.status.config(text=txt)

    # ---------- 1) problem
    def new_problem(self):
        self.stop_all()
        self.P = make_problem(int(self.vars["n"].get()), int(self.vars["seed"].get()),
                              float(self.vars["pen"].get()))
        self.ga, self.detail, self.segs, self.T, self.t = None, None, [], 0.0, 0.0
        self.lb.delete(0, "end")
        self.layout()
        self.draw_scene()
        self.draw_chart()
        P = self.P
        names = ", ".join(f"P{p + 1}" for p in P["ids"] if p != P["broken"])
        self.say(f"Bozuk parça: P{P['broken'] + 1}. Ona ulaşmak için önce şunlar sökülmeli: "
                 f"{names}.\nŞimdi ② Optimize et'e bas.")

    def layout(self):
        P = self.P
        n = P["n"]
        level = {}
        for p in range(n - 1, -1, -1):
            level[p] = 0 if not P["blk"][p] else 1 + max(level[j] for j in P["blk"][p])
        rows = []
        for lv in sorted(set(level.values())):
            ps = [p for p in range(n) if level[p] == lv]
            for i in range(0, len(ps), 5):
                rows.append(ps[i:i + 5])
        self.home = {}
        for ri, ps in enumerate(rows):
            w = 5 * (BW + 10)
            x0 = 20 + (w - len(ps) * (BW + 10)) / 2
            for k, p in enumerate(ps):
                self.home[p] = (x0 + k * (BW + 10), 60 + ri * (BH + 12))
        self.tray = {}
        self.spare = (CW - BW - 20, 60)

    # ---------- çizim
    def draw_scene(self):
        c, P = self.cv, self.P
        c.delete("all")
        c.create_text(230, 18, text="DÜZENEK (üstteki parçalar altındakileri kapatır)",
                      font=("Arial", 10, "bold"))
        c.create_text(540, 18, text="SÖKÜM TEPSİSİ", font=("Arial", 10, "bold"))
        c.create_text(CW - BW / 2 - 20, 42, text="YENİ PARÇA", fill="#1b8a4b",
                      font=("Arial", 9, "bold"))
        c.create_line(470, 30, 470, CH - 40, fill="#ccc", dash=(3, 3))
        self.title = c.create_text(CW / 2, CH - 12, text="", font=("Arial", 11, "bold"))
        # açıklama (lejant)
        lx = 10
        for col, txt in (("#8fb8ff", "sökülecek"), ("#ff8a8a", "bozuk"),
                         ("#d9d9d9", "dokunulmaz"), ("#8be0a4", "yeni parça")):
            c.create_rectangle(lx, CH - 36, lx + 12, CH - 24, fill=col, outline="black")
            c.create_text(lx + 16, CH - 30, text=txt, anchor="w", font=("Arial", 8))
            lx += 95
        for i, tn in enumerate(TOOLS):
            c.create_rectangle(lx, CH - 36, lx + 6, CH - 24, fill=TOOL_COL[i], outline="")
            c.create_text(lx + 10, CH - 30, text=tn, anchor="w", font=("Arial", 8))
            lx += 70
        self.ghost = c.create_rectangle(0, 0, 0, 0, outline="red", dash=(4, 3), width=2, state="hidden")
        self.items = {}
        for p in range(P["n"]):
            self.items[p] = self.mk_part(p, f"P{p + 1}")
        self.new_item = self.mk_part(P["broken"], f"P{P['broken'] + 1} yeni", fill="#8be0a4",
                                     force_tool=True)
        self.place(self.new_item, self.spare)
        c.itemconfig(self.new_item[0], width=2, outline="#1b8a4b")
        for p in range(P["n"]):
            self.place(self.items[p], self.home[p])

    def mk_part(self, p, label, fill=None, force_tool=False):
        c, P = self.cv, self.P
        if fill is None:
            fill = "#ff8a8a" if p == P["broken"] else ("#8fb8ff" if p in P["ids"] else "#d9d9d9")
        r = c.create_rectangle(0, 0, 0, 0, fill=fill, outline="black", width=1)
        s = c.create_rectangle(0, 0, 0, 0, fill=TOOL_COL[P["tool"][p]], outline="")
        t = c.create_text(0, 0, text=f"{label}\n{TOOLS[P['tool'][p]]}", font=("Arial", 8), justify="center")
        return (r, s, t)

    def place(self, it, pos):
        x, y = pos
        self.cv.coords(it[0], x, y, x + BW, y + BH)
        self.cv.coords(it[1], x, y, x + 6, y + BH)
        self.cv.coords(it[2], x + BW / 2 + 3, y + BH / 2)

    def draw_chart(self):
        c = self.chart
        c.delete("all")
        W, H, L, R, T, B = CW, CHART_H, 52, 12, 24, 22
        c.create_text(W / 2, 11, text="Toplam süre grafiği (aşağı inmesi = daha kısa süre = iyileşme)",
                      font=("Arial", 9, "bold"))
        ga = self.ga
        if not ga or not ga["hist"]:
            c.create_text(W / 2, H / 2, text="Optimizasyon başlayınca burada görünecek", fill="#888")
            return
        hist, G = ga["hist"], ga["gens"]
        vals = [v for h in hist for v in h] + [ga["base"]]
        mn, mx = min(vals), max(vals)
        if mx - mn < 1e-9:
            mx = mn + 1
        X = lambda i: L + (W - L - R) * i / max(1, G - 1)
        Y = lambda v: H - B - (H - B - T) * (v - mn) / (mx - mn)
        for k in range(5):
            v = mn + (mx - mn) * k / 4
            c.create_line(L, Y(v), W - R, Y(v), fill="#eee")
            c.create_text(L - 4, Y(v), text=f"{v:.0f}", anchor="e", font=("Arial", 8))
        c.create_text(L, H - 8, text="nesil 0", anchor="w", font=("Arial", 8))
        c.create_text(W - R, H - 8, text=f"nesil {G}", anchor="e", font=("Arial", 8))
        c.create_line(L, Y(ga["base"]), W - R, Y(ga["base"]), fill="#999", dash=(4, 3))
        c.create_text(W - R - 4, Y(ga["base"]) - 7, text="rastgele düzensiz sıra", anchor="e",
                      fill="#777", font=("Arial", 8))
        for k, col in ((1, "#e07a2f"), (0, "#2a6df4")):
            pts = []
            for i, h in enumerate(hist):
                pts += [X(i), Y(h[k])]
            if len(pts) >= 4:
                c.create_line(*pts, fill=col, width=2)
        c.create_text(L + 10, T + 4, text="● en iyi", fill="#2a6df4", anchor="w", font=("Arial", 8))
        c.create_text(L + 70, T + 4, text="● ortalama", fill="#e07a2f", anchor="w", font=("Arial", 8))

    # ---------- 2) genetik algoritma
    def toggle_ga(self):
        if self.ga_running:
            self.ga_running = False          # durdur -> o ana kadarki en iyiyle bitir
            return
        self.stop_all()
        P = self.P
        pop_n = int(self.vars["pop"].get())
        rnd = random.Random(int(self.vars["seed"].get()))

        def rc():
            a, b = P["ids"][:], P["ids"][:]
            rnd.shuffle(a)
            rnd.shuffle(b)
            return [a, b]

        pop = [rc() for _ in range(pop_n)]
        fit = [evaluate(P, x)[0] for x in pop]
        base = evaluate(P, [P["ids"][:], P["ids"][:]])[0]
        bt, bc = min(zip(fit, pop), key=lambda z: z[0])
        self.ga = dict(rnd=rnd, pop=pop, fit=fit, gen=0, gens=int(self.vars["gens"].get()),
                       el=int(self.vars["el"].get()), tk=int(self.vars["tk"].get()),
                       bt=bt, bc=bc, hist=[], base=base, n=pop_n)
        self.ga_running = True
        self.b2.config(text="■ Durdur")
        self.ga_step()

    def ga_step(self):
        ga, P = self.ga, self.P
        if not self.ga_running or ga["gen"] >= ga["gens"]:
            self.finish_ga()
            return
        rnd, n = ga["rnd"], ga["n"]
        cx, mut = float(self.vars["cx"].get()), float(self.vars["mut"].get())
        for _ in range(max(1, 3000 // (n * P["n"]))):          # arayüz donmasın diye küçük partiler
            if ga["gen"] >= ga["gens"]:
                break
            pop, fit = ga["pop"], ga["fit"]
            order = sorted(range(n), key=lambda i: fit[i])
            new = [pop[i] for i in order[:ga["el"]]]
            pick = lambda: pop[min((rnd.randrange(n) for _ in range(ga["tk"])), key=lambda i: fit[i])]
            while len(new) < n:
                p1, p2 = pick(), pick()
                if rnd.random() < cx:
                    ch = [ox(p1[0], p2[0], rnd), ox(p1[1], p2[1], rnd)]
                else:
                    ch = [p1[0][:], p1[1][:]]
                if rnd.random() < mut:
                    ch[0] = mutate(ch[0], rnd)
                if rnd.random() < mut:
                    ch[1] = mutate(ch[1], rnd)
                new.append(ch)
            ga["pop"] = new
            ga["fit"] = [evaluate(P, x)[0] for x in new]
            i = min(range(n), key=lambda k: ga["fit"][k])
            if ga["fit"][i] < ga["bt"]:
                ga["bt"], ga["bc"] = ga["fit"][i], new[i]
            ga["gen"] += 1
            ga["hist"].append((ga["bt"], sum(ga["fit"]) / n))
        self.draw_chart()
        self.say(f"Optimize ediliyor... nesil {ga['gen']}/{ga['gens']}\n"
                 f"şu ana kadarki en iyi süre: {ga['bt']:.1f} sn")
        self.root.after(1, self.ga_step)

    def finish_ga(self):
        self.ga_running = False
        self.b2.config(text="② Optimize et (başlat / durdur)")
        ga, P = self.ga, self.P
        total, self.detail = evaluate(P, ga["bc"])
        self.segs, t = [], 0.0
        for i, (kind, p, tt, sw) in enumerate(self.detail):
            if sw and P["pen"] > 0:
                self.segs.append(("Alet", p, t, P["pen"], i))
                t += P["pen"]
            self.segs.append((kind, p, t, tt, i))
            t += tt
        self.T = t
        rem_order = [p for k, p, _, _ in self.detail if k == "Sök"]
        self.tray = {p: (490, 50 + i * (BH + 4)) for i, p in enumerate(rem_order)}
        self.lb.delete(0, "end")
        for i, (kind, p, tt, sw) in enumerate(self.detail, 1):
            self.lb.insert("end", f"{i:2d}. {kind:8s} P{p + 1:<2d} {TOOLS[P['tool'][p]]:9s} {tt:4.1f}s"
                           + (f" +{P['pen']:g}s alet" if sw else ""))
        gain = (ga["base"] - total) / ga["base"] * 100
        self.say(f"BİTTİ. Düzensiz sıra: {ga['base']:.1f} sn → bulunan en iyi sıra: {total:.1f} sn "
                 f"(%{gain:.1f} kısa).\nŞimdi ③ Animasyonu oynat'a bas.")
        self.draw_chart()
        self.t = 0.0
        self.draw_scene()
        self.render(0.0)

    # ---------- 3) animasyon
    def toggle_play(self):
        if not self.detail:
            self.say("Önce ② Optimize et'e bas, sonra animasyonu oynatabilirsin.")
            return
        if self.ga_running:
            return
        if self.playing:
            self.playing = False
            self.b3.config(text="③ Animasyonu oynat / duraklat")
            return
        if self.t >= self.T:
            self.t = 0.0
        self.playing = True
        self.b3.config(text="⏸ Duraklat")
        self.tick()

    def rewind(self):
        self.playing = False
        self.b3.config(text="③ Animasyonu oynat / duraklat")
        self.t = 0.0
        if self.detail:
            self.render(0.0)

    def stop_all(self):
        self.playing = False
        self.ga_running = False
        self.b3.config(text="③ Animasyonu oynat / duraklat")
        self.b2.config(text="② Optimize et (başlat / durdur)")

    def tick(self):
        if not self.playing:
            return
        self.t += 0.03 * float(self.vars["speed"].get())
        if self.t >= self.T:
            self.t = self.T
            self.playing = False
            self.b3.config(text="③ Animasyonu oynat / duraklat")
        self.render(self.t)
        if self.playing:
            self.root.after(30, self.tick)

    def render(self, t):
        P, c = self.P, self.cv
        pos = {p: self.home[p] for p in range(P["n"])}
        new, newdone, msg, cur_idx, active = self.spare, False, "Hazır", None, None
        removed_b = False
        lerp = lambda a, b, u: (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)
        for kind, p, st, du, idx in self.segs:
            if t >= st + du:
                if kind == "Sök":
                    pos[p] = self.tray[p]
                    removed_b |= p == P["broken"]
                elif kind == "Tak":
                    pos[p] = self.home[p]
                elif kind == "Yeni tak":
                    new, newdone = self.home[p], True
            elif t >= st:
                u = (t - st) / du
                u = u * u * (3 - 2 * u)
                cur_idx, nm = idx, f"P{p + 1} ({TOOLS[P['tool'][p]]})"
                if kind == "Sök":
                    pos[p], active, msg = lerp(self.home[p], self.tray[p], u), p, f"SÖKÜLÜYOR: {nm}"
                elif kind == "Tak":
                    pos[p], active, msg = lerp(self.tray[p], self.home[p], u), p, f"TAKILIYOR: {nm}"
                elif kind == "Yeni tak":
                    new, active, msg = lerp(self.spare, self.home[p], u), "new", f"YENİ PARÇA TAKILIYOR: {nm}"
                else:
                    msg = f"ALET DEĞİŞTİRİLİYOR → {TOOLS[P['tool'][p]]}  (+{P['pen']:g} sn kayıp)"
        if t >= self.T and self.segs:
            msg = "TAMAMLANDI"
        for p in range(P["n"]):
            self.place(self.items[p], pos[p])
            c.itemconfig(self.items[p][0], width=3 if active == p else 1,
                         outline="#e07a2f" if active == p else "black")
        self.place(self.new_item, new)
        c.itemconfig(self.new_item[0], outline="#e07a2f" if active == "new" else "#1b8a4b")
        hx, hy = self.home[P["broken"]]
        c.coords(self.ghost, hx, hy, hx + BW, hy + BH)
        c.itemconfig(self.ghost, state="normal" if (removed_b and not newdone) else "hidden")
        c.itemconfig(self.title, text=f"{msg}   |   geçen süre: {min(t, self.T):.1f} / {self.T:.1f} sn")
        self.lb.selection_clear(0, "end")
        if cur_idx is not None:
            self.lb.selection_set(cur_idx)
            self.lb.see(cur_idx)
