"""Worked example: build a journal club deck on the ICRAKI trial (French).

Run with: python3 build_deck.py
Every number on the slides is copied from Gaudry et al., NEJM 2026 (main text,
Tables 1-2, Figures 1-2) or from the Palevsky editorial. Nothing is recomputed.
"""
import sys
from pathlib import Path

# generate_pptx_templates ships with the present-paper skill of medsci-skills
# (plugin medsci-presentation), installed by /kit: put its folder on sys.path.
_helpers = sorted(Path.home().glob(".claude/plugins/cache/medsci-skills/*/*/skills/present-paper/references/generate_pptx_templates.py"))
if not _helpers:
    sys.exit("generate_pptx_templates.py not found: install medsci-presentation@medsci-skills (/kit)")
sys.path.insert(0, str(_helpers[-1].parent))
import generate_pptx_templates as T  # noqa: E402
from pptx.util import Inches, Pt  # noqa: E402
from PIL import Image  # noqa: E402

import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).parent
FIG = HERE / "figures"
OUT = HERE / "ICRAKI_journal_club_2026-10-29.pptx"
CITE = "Gaudry S, et al. N Engl J Med 2026. doi:10.1056/NEJMoa2608397"


# ─── Figure: non-inferiority plot from published estimates ──────────────────
def make_ni_figure(path):
    plt.rcParams["font.family"] = "Arial"
    navy, coral, muted = "#1B2A4A", "#D55E00", "#777777"
    fig, axes = plt.subplots(2, 1, figsize=(7.2, 5.0), dpi=300)

    ax = axes[0]
    ax.axvline(0, color=muted, lw=1)
    ax.axvline(7.5, color=coral, lw=1.6, ls="--")
    ax.errorbar(6.28, 0, xerr=[[6.28 + 1.22], [13.79 - 6.28]], fmt="s",
                color=navy, ms=9, capsize=6, lw=2.2)
    ax.text(7.75, 0.3, "marge de non-infériorité\n+7,5 points", color=coral,
            fontsize=10, va="bottom")
    ax.text(-4.8, -0.32, "+6,28 (−1,22 à 13,79)", ha="left", va="top",
            fontsize=12, color=navy, fontweight="bold")
    ax.set_xlim(-5, 18)
    ax.set_xlabel("Différence de risque ajustée IHD − CRRT (points de %)", fontsize=10)
    ax.set_title("Critère principal : MAKE à J90", loc="left", fontsize=12,
                 color=navy, fontweight="bold")

    ax = axes[1]
    ax.set_xscale("log")
    ax.axvline(1, color=muted, lw=1)
    ax.axvline(1.27, color=coral, lw=1.6, ls="--")
    ax.errorbar(1.30, 0, xerr=[[1.30 - 1.04], [1.63 - 1.30]], fmt="s",
                color=navy, ms=9, capsize=6, lw=2.2)
    ax.text(1.29, 0.3, "marge HR 1,27", color=coral, fontsize=10, va="bottom")
    ax.text(0.71, -0.32, "HR 1,30 (1,04 à 1,63)", ha="left", va="top",
            fontsize=12, color=navy, fontweight="bold")
    ax.set_xlim(0.7, 2.0)
    ax.set_xticks([0.7, 0.8, 1.0, 1.27, 1.6, 2.0])
    ax.set_xticklabels(["0,7", "0,8", "1", "1,27", "1,6", "2"])
    ax.minorticks_off()
    ax.set_xlabel("Hazard ratio de décès à J90, IHD vs CRRT (échelle log)", fontsize=10)
    ax.set_title("Mortalité à J90", loc="left", fontsize=12, color=navy,
                 fontweight="bold")

    for a in axes:
        a.set_ylim(-0.8, 0.9)
        a.set_yticks([])
        for s in ("top", "right", "left"):
            a.spines[s].set_visible(False)
    fig.text(0.98, 0.005, "← en faveur de l'IHD      en faveur de la CRRT →",
             ha="right", fontsize=9, color=muted)
    plt.tight_layout()
    plt.savefig(path, dpi=300)
    plt.close(fig)


# ─── Local helpers (aspect-preserving image, compact table, notes) ──────────
def _blank(prs, title, citation=CITE):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    T._set_bg(s, T.BG)
    T._add_title(s, title)
    T._add_rule(s, T.ML, T.RULE_Y, T.CW)
    if citation:
        T._add_citation(s, citation)
    return s


def _picture(slide, path, x, y, max_w, max_h):
    w, h = Image.open(path).size
    scale = min(max_w / w, max_h / h)
    slide.shapes.add_picture(str(path), x, y, int(w * scale), int(h * scale))
    return int(w * scale)


def image_left(prs, title, img, bullets, notes, header="À retenir",
               max_w=Inches(6.6), citation=CITE):
    s = _blank(prs, title, citation)
    used = _picture(s, img, T.ML, T.BODY_Y + Inches(0.1), max_w, Inches(5.5))
    rx = T.ML + used + Inches(0.35)
    rw = T.ML + T.CW - rx
    T._add_text(s, header, rx, T.BODY_Y + Inches(0.1), rw, Inches(0.4),
                font_size=18, bold=True, color=T.TEAL)
    T._add_bullets(s, bullets, rx, T.BODY_Y + Inches(0.55), rw, Inches(5.0),
                   font_size=17, space_after=10)
    note(s, notes)


def table(prs, title, headers, rows, notes, footer="", col_w=None,
          row_h=Inches(0.42), font=14, citation=CITE):
    s = _blank(prs, title, citation)
    n = len(rows) + 1
    shp = s.shapes.add_table(n, len(headers), T.ML, Inches(1.5), T.CW, row_h * n)
    tbl = shp.table
    if col_w:
        for j, frac in enumerate(col_w):
            tbl.columns[j].width = int(T.CW * frac)
    for i in range(n):
        tbl.rows[i].height = row_h
    for j, h in enumerate(headers):
        c = tbl.cell(0, j)
        c.fill.solid()
        c.fill.fore_color.rgb = T.TEAL
        c.text = h
        for r in c.text_frame.paragraphs[0].runs:
            r.font.bold, r.font.size, r.font.color.rgb = True, Pt(font), T.WHITE
    for i, row in enumerate(rows, start=1):
        for j, v in enumerate(row):
            c = tbl.cell(i, j)
            c.fill.solid()
            c.fill.fore_color.rgb = T.RGBColor(0xF5, 0xF7, 0xFA) if i % 2 == 0 else T.WHITE
            c.text = v
            for r in c.text_frame.paragraphs[0].runs:
                r.font.size, r.font.color.rgb = Pt(font), T.GRAY
    if footer:
        T._add_text(s, footer, T.ML, Inches(1.5) + row_h * n + Inches(0.15), T.CW,
                    Inches(0.8), font_size=14, italic=True, color=T.MUTED)
    note(s, notes)


def text(prs, title, bullets, notes, citation=CITE, size=20):
    s = _blank(prs, title, citation)
    T._add_bullets(s, bullets, T.ML, T.BODY_Y + Inches(0.15), T.CW, T.BODY_H,
                   font_size=size, space_after=12)
    note(s, notes)


def two_col(prs, title, lh, ll, rh, rl, notes, citation=CITE, size=17):
    s = _blank(prs, title, citation)
    cw = (T.CW - Inches(0.4)) / 2
    rx = T.ML + cw + Inches(0.4)
    for x, h, lines in ((T.ML, lh, ll), (rx, rh, rl)):
        T._add_text(s, h, x, T.BODY_Y + Inches(0.1), cw, Inches(0.4),
                    font_size=18, bold=True, color=T.TEAL)
        T._add_bullets(s, lines, x, T.BODY_Y + Inches(0.55), cw, Inches(5.0),
                       font_size=size, space_after=9)
    note(s, notes)


def note(slide, txt):
    slide.notes_slide.notes_text_frame.text = txt.strip()


def last_note(prs, txt):
    note(prs.slides[-1], txt)


def fix_app_xml(path):
    """Sync docProps/app.xml slide/notes counts (PowerPoint Mac repair dialog)."""
    import re
    import shutil
    import zipfile
    tmp = path.with_suffix(".tmp.pptx")
    with zipfile.ZipFile(path) as zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
        names = zin.namelist()
        n_sl = len([n for n in names if re.fullmatch(r"ppt/slides/slide\d+\.xml", n)])
        n_no = len([n for n in names if re.fullmatch(r"ppt/notesSlides/notesSlide\d+\.xml", n)])
        for n in names:
            data = zin.read(n)
            if n == "docProps/app.xml":
                x = data.decode()
                x = re.sub(r"<Slides>\d+</Slides>", f"<Slides>{n_sl}</Slides>", x)
                x = re.sub(r"<Notes>\d+</Notes>", f"<Notes>{n_no}</Notes>", x)
                data = x.encode()
            zout.writestr(n, data)
    shutil.move(tmp, path)
    return n_sl, n_no


# ─── Deck ───────────────────────────────────────────────────────────────────
def build():
    make_ni_figure(FIG / "fig_ni.png")
    prs = T.new_presentation()

    # 1 Title
    T.T_lead(prs,
             "Intermittent or Continuous Renal-Replacement Therapy in Acute Kidney Injury",
             subtitle="L'essai ICRAKI  ·  Gaudry S, et al. N Engl J Med 2026  ·  éditorial : Palevsky PM, N Engl J Med 2026",
             authors="Journal club  ·  <date>  ·  <votre nom>",
             citation_footer="doi:10.1056/NEJMoa2608397  ·  NCT06032884")
    last_note(prs, """
(0:30) Article proposé par <collègue> : ICRAKI, publié en ligne dans le NEJM le 14 octobre, avec l'éditorial de Paul Palevsky.
Petite note locale : si des collègues de votre service figurent dans le DSMB ou parmi les auteurs (voir les remerciements de l'article), le dire ici et les inviter à répondre aux questions sur l'arrêt précoce.
Plan : la question, le design, les résultats, la lecture critique, l'éditorial, puis la discussion.
""")

    # 2 Question
    text(prs, "La question : quelle technique d'EER en première intention ?", [
        "• IHD : séances de 3 à 6 h, correction rapide, une machine pour plusieurs patients",
        "• CRRT : épuration lente et continue, moins de stress hémodynamique en théorie",
        "• KDIGO 2012 : suggestion faible en faveur de la CRRT si instabilité hémodynamique",
        "• Essais anciens (> 15 ans), petits : pas de différence de mortalité (Hemodiafe 2006) ;"
        " un essai de 2001 défavorable à la CRRT",
        "• AKIKI, IDEAL-ICU, STARRT-AKI : sans urgence, on peut différer l'EER",
        "    → on peut maintenant comparer les techniques chez des patients avec une vraie indication",
        "• Deux analyses secondaires discordantes : AKIKI + IDEAL-ICU, mortalité J60 plus élevée"
        " sous CRRT (HR 1,26 ; 1,01 à 1,60) ; STARRT-AKI, moins de décès ou de dépendance à l'EER"
        " à J90 sous CRRT (OR 0,81 ; 0,66 à 0,99)",
        "• Hypothèse ICRAKI : l'IHD est non inférieure à la CRRT",
    ], """
(1:30) Le débat IHD contre CRRT dure depuis 25 ans. Les essais randomisés sont anciens et petits ; le plus grand, Hemodiafe de Vinsonneau en 2006, ne montrait pas de différence, et le seul essai discordant, Mehta 2001, trouvait plus de décès sous CRRT.
Ce qui a changé : les essais sur le timing (AKIKI, IDEAL-ICU, STARRT-AKI) ont montré qu'on peut attendre en l'absence d'urgence. Beaucoup de patients des anciens essais n'auraient jamais eu besoin d'EER. ICRAKI ne randomise que des patients avec une indication documentée.
Deux analyses secondaires d'essais sur le timing, où le clinicien choisissait la technique, donnaient des résultats opposés : c'est l'équipoise invoquée par les auteurs.
Gaudry 2022 (AKIKI + IDEAL-ICU, 543 patients du bras précoce, score de propension) : mortalité J60 de 54,4 % sous CRRT contre 46,5 % sous IHD, HR 1,26 (1,01 à 1,60), avec l'excès concentré chez les moins graves (SOFA 3 à 10, HR 1,82). Wald 2023 (STARRT-AKI, 1590 CRRT et 606 IHD) : moins de décès ou de dépendance à l'EER à J90 sous CRRT, OR 0,81 (0,66 à 0,99), surtout par moins de dépendance (OR 0,61). Pour Wald 2023, je n'ai lu que le résumé.
À garder pour la discussion : ICRAKI, fait par le même groupe que Gaudry 2022, renverse ce résultat. Dans ICRAKI, l'écart en faveur de la CRRT est même plus grand chez les moins graves. Une analyse observationnelle avec score de propension peut donner la mauvaise direction, à cause du biais d'indication.
Les trials historiques sont cités d'après l'introduction et la discussion d'ICRAKI.
""", size=18)

    # 3 Design
    two_col(prs, "Méthodes : essai ouvert, multicentrique, de non-infériorité",
            "Population", [
                "• Adultes en réanimation avec IRA et ≥ 1 critère reconnu d'initiation de l'EER",
                "• Ventilation invasive et/ou catécholamines pour le même épisode",
                "• Exclus : lésion cérébrale ou HTIC, intoxication par un toxique dialysable",
                "• 42 réanimations françaises (38 ont inclus), octobre 2023 à juillet 2025",
                "• Consentement différé autorisé",
            ],
            "Intervention, comparateur, critère", [
                "• IHD : techniques diffusives uniquement",
                "• CRRT : CVVHD, CVVH ou CVVHDF au choix du clinicien",
                "• Technique maintenue de J0 à J3 ; changement autorisé dès J4",
                "• Randomisation 1:1 stratifiée : centre, bilan hydrique ≥ 6 L, catécholamines > 0,5 µg/kg/min",
                "• Critère principal : MAKE J90 = décès, dépendance à l'EER ou créatinine > 25 % au-dessus de la base",
                "• Marge NI +7,5 points ; 1000 patients prévus (puissance 80 %, α unilatéral 0,025)",
            ], """
(2:00) Design pragmatique : on compare la technique de démarrage, pas une technique pour tout le séjour. Quatre jours imposés, ensuite liberté.
Les centres avaient l'expérience des deux techniques ; beaucoup avaient déjà participé aux grands essais sur l'EER (AKIKI, IDEAL-ICU, AKIKI 2, STARRT-AKI).
Stratification sur deux facteurs qui influencent le choix de la technique en pratique : surcharge hydrique et dose de catécholamines.
Le MAKE à J90 : décès, dépendance à la dialyse, ou créatinine à J90 supérieure de plus de 25 % à la base. La marge de 7,5 points correspond à environ 10 % d'augmentation relative du risque, selon les auteurs.
Point à garder en tête : hypothèse de 75 % de MAKE. Dans une population aussi grave, le MAKE sera dominé par la mortalité.
""")

    # 4 Population
    table(prs, "Population : des patients très graves, deux bras comparables",
          ["Caractéristique", "IHD (n = 260)", "CRRT (n = 275)"], [
              ["Âge, ans", "65,2 ± 11,5", "64,1 ± 11,7"],
              ["SOFA", "12,2 ± 3,0", "12,0 ± 3,4"],
              ["SAPS III", "51,7 ± 13,9", "51,3 ± 14,7"],
              ["Choc septique", "46,7 %", "42,5 %"],
              ["SDRA", "44,4 %", "50,0 %"],
              ["Ventilation invasive, jour de randomisation", "84,2 %", "83,6 %"],
              ["Catécholamines, jour de randomisation", "79,2 %", "78,2 %"],
              ["Noradrénaline, médiane (IQR), µg/kg/min", "0,4 (0,2 à 1,4)", "0,4 (0,2 à 1,2)"],
              ["Bilan hydrique cumulé ≥ 6 L", "35,4 %", "37,1 %"],
              ["IRC préexistante", "21,9 %", "15,4 %"],
              ["Admission chirurgicale urgente", "18,1 %", "9,5 %"],
          ], """
(1:30) 554 randomisés, 535 dans la population ITT (les patients non traités par EER ou dont les familles ont refusé l'utilisation des données sont exclus : c'est une ITT modifiée).
SOFA à 12, trois quarts sous catécholamines, plus de 80 % ventilés : c'est la population la plus grave jamais randomisée sur cette question.
Indications de démarrage dans l'annexe : environ un tiers hyperkaliémie, un tiers acidose, 40 % oligoanurie de plus de 3 jours.
Deux déséquilibres : plus d'IRC et plus de chirurgie urgente sous IHD. Ajusté sur le type d'admission et le sepsis (Tab. S6), le HR de décès reste à 1,26 (1,01 à 1,58).
""", footer="Délai médian admission-randomisation : 3 jours dans les deux bras. Ajusté sur type d'admission et sepsis : HR de décès 1,26 (1,01 à 1,58) (Tab. S6).",
          col_w=[0.56, 0.22, 0.22], row_h=Inches(0.4), font=14)

    # 5 Delivery: modality over time (Fig. S2)
    image_left(prs, "Délivrance : ICRAKI compare une stratégie de démarrage",
               FIG / "figS2_modality.png", [
                   "• Changement de technique : 21,9 % IHD → CRRT ; 42,5 % CRRT → IHD",
                   "• Délai médian : J5 (IHD) et J6 (CRRT)",
                   "• Avant J4 (hors protocole) : 10 IHD (3,8 %), 9 CRRT (3,3 %)",
                   "• Au moment du passage CRRT → IHD : 47 % sous catécholamines, noradrénaline médiane 0,18 µg/kg/min",
                   "• Durée médiane de l'EER : 5 j sous IHD, 7 j sous CRRT",
               ], """
(1:30) La figure S2 du supplément montre, jour par jour, la technique réellement délivrée dans chaque bras (bleu = intermittent, orange = continu).
Dans le bras CRRT, la bascule vers l'IHD commence dès J4 et dépasse 50 % des jours-patient après la première semaine. Dans le bras IHD, entre un tiers et la moitié des jours-patient passent en continu après J7.
Les patients passés de la CRRT à l'IHD étaient en majorité sevrés ou presque des amines (47 % encore sous catécholamines, à faible dose). C'est la désescalade classique.
On mesure donc l'effet de la technique pendant la phase la plus aiguë, les 4 premiers jours. Les changements hors protocole avant J4 sont rares.
""", max_w=Inches(6.6), citation=CITE + "  ·  Supplément, Figure S2")

    # 6 Primary outcome
    image_left(prs, "Critère principal : la non-infériorité de l'IHD n'est pas démontrée",
               FIG / "fig_ni.png", [
                   "• MAKE J90 : 78,1 % sous IHD vs 71,6 % sous CRRT",
                   "• RR ajusté 1,09 (0,98 à 1,20), p = 0,10",
                   "• Borne supérieure 13,79 > marge 7,5 : NI non démontrée",
                   "• Supériorité de la CRRT testée ensuite : non significative",
                   "• Per-protocole (n = 512) : +6,03 (−1,62 à 13,68)",
                   "• Mortalité seule : HR 1,30, au-delà de la marge de 1,27",
               ], """
(2:00) Lecture du graphique : le carré est l'estimation, la ligne pointillée orange est la marge. Pour conclure à la non-infériorité, toute la barre doit être à gauche de la marge. Ici la borne supérieure est à presque 14 points : non-infériorité non démontrée.
Selon la hiérarchie prédéfinie, on teste ensuite la supériorité de la CRRT : l'IC croise zéro, donc pas de supériorité démontrée sur le MAKE.
Le même test hiérarchique s'appliquait à chaque composante. Pour la mortalité, la marge était un HR de 1,27 : l'IC entier est au-dessus de 1, l'IHD fait pire que la CRRT sur la mortalité.
Le MAKE est ici surtout un critère de mortalité : 164 des 203 MAKE sous IHD sont des décès, 147 des 197 sous CRRT. Les composantes rénales portent sur moins de 100 survivants par bras : aucune conclusion possible (tableau en annexe).
Graphique redessiné à partir des estimations publiées (Tableau 2), pas des données individuelles.
""", header="Lecture", max_w=Inches(6.9))

    # 7 Mortality
    image_left(prs, "Mortalité J90 : 63 % sous IHD contre 54 % sous CRRT",
               FIG / "fig1_km.png", [
                   "• Kaplan-Meier J28 : 53,6 % vs 44,8 %",
                   "• Kaplan-Meier J60 : 62,2 % vs 50,7 %",
                   "• Kaplan-Meier J90 : 63,3 % vs 53,6 %",
                   "• HR 1,30 (1,04 à 1,63), Cox ajusté sur les facteurs de stratification",
                   "• Courbes proches la 1re semaine, séparées ensuite, puis parallèles",
                   "• DSMB : arrêt recommandé sur la mortalité J28",
               ], """
(2:00) C'est le résultat qui fait la une. Près de 10 points de mortalité absolue d'écart à J90, déjà présents à J28.
Regardez la forme : les courbes sont proches la première semaine, puis divergent pendant la deuxième semaine, à peu près au moment où la moitié du bras CRRT est passée à l'IHD. Ensuite elles restent parallèles : l'excès de mortalité se fait tôt, puis plus rien ne bouge.
4 patients au statut vital inconnu à J90 ont été considérés vivants. Avec le centre en effet aléatoire (Tab. S7), HR 1,32 (1,05 à 1,65), sans interaction traitement × centre.
Attention au biais d'un essai arrêté précocement sur un excès de mortalité : on en parle dans la lecture critique.
""", max_w=Inches(6.6), citation=CITE + "  ·  Figure 1")

    # 9 Subgroups
    image_left(prs, "Sous-groupes : même direction partout, aucun n'a la puissance",
               FIG / "fig2_subgroups.png", [
                   "• Pas d'hétérogénéité selon les auteurs ; p d'interaction non montrés dans l'article",
                   "• Effet présent aussi sans catécholamines : 75,4 % vs 58,1 %",
                   "• Avec catécholamines : 79,5 % vs 76,6 %",
                   "• IC non ajustés, sous-groupes de 40 à 230 patients",
                   "• Mortalité J90 post hoc (Fig. S4), IHD vs CRRT : sans catécholamines 60,0 % vs 36,6 % ; sans ventilation 56,1 % vs 28,9 %",
               ], """
(1:30) Toutes les estimations sont à droite de zéro, mais presque tous les intervalles croisent zéro.
Le sous-groupe qui intrigue : sans catécholamines, le patient « stable », chez qui on choisirait volontiers l'IHD. L'écart y est numériquement plus grand qu'avec catécholamines. Les auteurs en tirent que le bénéfice de la CRRT ne serait pas limité aux instables. Prudence : 65 et 74 patients, aucun test d'interaction montré.
Sur la mortalité (figure S4, post hoc, en annexe), l'écart est encore plus marqué chez les patients sans amines et sans ventilation : ce sont les moins graves, chez qui la CRRT devrait apporter le moins en théorie. Petits effectifs, IC larges, analyse post hoc : à présenter comme un signal.
Côté KDIGO, c'est un argument contre l'idée que l'IHD est sûre dès que le patient n'est pas sous amines.
""", max_w=Inches(5.6), citation=CITE + "  ·  Figure 2")

    # 10 Hemodynamic tolerance (Table S8, post hoc)
    table(prs, "Tolérance hémodynamique : seul indice de mécanisme",
          ["Jours d'EER (Tab. S8)", "IHD", "CRRT", "Effet (IC 95 %)"], [
              ["Jours avec ≥ 1 événement hypotensif", "29,0 %", "25,1 %", "OR 1,42 (0,96 à 2,08)"],
              ["Jours avec escalade transitoire des catécholamines", "25,2 %", "21,2 %", "OR 1,49 (1,01 à 2,20)"],
              ["Jours avec remplissage > 250 ml", "10,5 %", "9,6 %", "OR 1,35 (0,87 à 2,09)"],
              ["PAM minimale quotidienne, mm Hg", "64 (59 à 70)", "63 (59 à 70)", "diff. −0,8 (−2,8 à 1,2)"],
              ["Dose minimale quotidienne de catécholamines", "0,9 (0,3 à 2,5)", "0,6 (0,3 à 1,6)", "ratio 1,32 (1,06 à 1,64)"],
              ["Dose maximale quotidienne de catécholamines", "2,4 (1,0 à 5,5)", "1,8 (0,9 à 4,1)", "ratio 1,38 (1,15 à 1,65)"],
              ["Événements hypotensifs par patient", "1 (0 à 3)", "1 (0 à 4)", "RR 1,02 (0,81 à 1,28)"],
          ], """
(1:30) Le tableau S8 est la seule piste de mécanisme. Même PAM minimale, mais pour l'obtenir il a fallu plus d'amines sous IHD : doses minimales et maximales quotidiennes plus élevées d'environ un tiers, et plus de jours avec escalade transitoire.
Les complications « classiques » diffèrent peu (tableau 2 de l'article) : hémorragie 23,5 % contre 21,5 %, thrombopénie 41,3 % contre 39,1 %, troubles du rythme sévères 5,4 % contre 3,6 %, bactériémie 6,2 % contre 7,3 %.
Deux réserves. Analyse post hoc, modèles mixtes, IC non ajustés. Et la définition de l'hypotension a été changée en cours de route : le protocole prévoyait PAS < 80 mmHg ou chute > 50 mmHg ; faute de mesures disponibles, elle est devenue « initiation ou escalade des amines, ou remplissage > 250 ml ». C'est une définition par le traitement, sensible aux habitudes des équipes dans un essai ouvert.
""", footer="Post hoc, modèles mixtes ajustés sur la stratification, IC non ajustés. Hypotension : définition modifiée vs protocole (initialement PAS < 80 mmHg ou chute > 50 mmHg).",
          col_w=[0.42, 0.17, 0.17, 0.24], row_h=Inches(0.48), font=14,
          citation=CITE + "  ·  Supplément, Tableau S8")

    # 11 Critique 1
    text(prs, "Lecture critique (1) : un essai arrêté précocement", [
        "• 554 patients randomisés sur 1000 prévus : puissance réduite pour le MAKE et surtout ses composantes rénales",
        "• Arrêt pour surmortalité sous IHD (bras expérimental) : ampleur de l'effet probablement surestimée (les auteurs l'écrivent)",
        "• Analyses intermédiaires bayésiennes, descriptives, sans règle d'arrêt prédéfinie",
        "• Prévu : 300 et 600 patients. Fait : 300 (avril 2025), 450 (juillet, suspension), revue J28 complète (nov.)",
        "• Arrêt : probabilité a posteriori de 97,1 % d'une mortalité J28 plus élevée sous IHD",
        "• Test de supériorité de la CRRT absent du protocole, ajouté au SAP le 24/11/2025, jour de l'arrêt",
        "• Message des auteurs : la direction de l'effet est plus fiable que sa taille",
    ], """
(1:30) L'essai a été arrêté pour un excès de mortalité dans le bras expérimental, l'IHD : c'est un arrêt pour nocivité, pas pour bénéfice. Mais le biais est le même dans les deux sens : un essai arrêté quand une analyse intermédiaire franchit un seuil s'arrête au moment où la fluctuation aléatoire a élargi l'écart, donc il surestime l'effet, d'autant plus qu'il est petit. Ici, 554 patients et un peu plus de 300 décès.
Le supplément explique le « three interim analyses » de l'article : deux analyses étaient prévues (300 et 600 patients). Après la première, en avril 2025, le DSMB a avancé la deuxième à 450 patients. En juillet 2025, il a suspendu les inclusions en attendant le suivi J28 de tous les patients, puis a recommandé l'arrêt définitif en novembre 2025.
Méthode : modèle bêta-binomial bayésien sur la mortalité J28, prior centré sur 55 % dans chaque bras, avec analyses de sensibilité sur les priors. Probabilité a posteriori de 97,1 % que la mortalité soit plus élevée sous IHD. Pas de règle d'arrêt formelle (ni O'Brien-Fleming, ni seuil bayésien prédéfini) : décision de jugement, puis du promoteur.
Point de transparence : le protocole ne prévoyait qu'un test de supériorité de l'IHD (si la non-infériorité était démontrée). Le test de supériorité de la CRRT, qui fonde la phrase « mortalité plus élevée sous IHD », apparaît dans la version 0.1 du SAP datée du 24 novembre 2025, le jour de la recommandation d'arrêt. Sans effet sur le MAKE, test non significatif. Chronologie complète en annexe.
Question pour les collègues membres du DSMB, s'il y en a dans la salle : quel seuil de probabilité aviez-vous en tête, pourquoi avancer la deuxième analyse, et le DSMB a-t-il vu la modification du SAP ?
""")

    # 12 Critique 2
    two_col(prs, "Lecture critique (2) : validité interne et externe",
            "Validité interne", [
                "• Essai ouvert : co-interventions (fluides, vasopresseurs) non décrites",
                "• ITT modifiée : 554 randomisés, 535 analysés",
                "• Changements fréquents après J3 : effet d'une stratégie initiale",
                "• IHD : Kt/V ≈ 1 par séance, sous la cible du protocole",
                "• Hypotension redéfinie par le traitement, après le SAP final",
                "• Créatinine de base estimée (MDRD) chez 28,6 % des patients",
            ],
            "Validité externe", [
                "• Centres français experts des deux techniques",
                "• Indications strictes d'EER : mortalité de 54 à 63 %",
                "• IHD diffusive classique : pas de SLED/PIRRT testée",
                "• Effet centre en effet aléatoire : HR 1,32 (1,05 à 1,65), pas d'interaction (Tab. S7)",
                "• Adhésion au dialysat refroidi et au sodium élevé non rapportée",
            ], """
(1:30) Interne : l'essai ouvert est inévitable, mais on ne sait rien de la gestion des fluides et des amines en dehors de l'EER. Le critère « décès » reste objectif.
Externe : ces patients sont plus graves que dans les essais anciens, et l'IHD testée est l'IHD diffusive standard. La question des techniques hybrides (SLED, PIRRT), très utilisées ailleurs, reste entière.
L'analyse par centre (38 centres, de 1 à 39 patients chacun) répond à l'objection « les centres ne savaient pas faire d'IHD en réa ». Mais on ne sait pas si l'IHD a été faite avec dialysat refroidi et sodium élevé, comme le recommandait le protocole : c'est justement ce qui conditionne la tolérance hémodynamique.
""")

    # 13 Editorial
    text(prs, "Éditorial de Palevsky : quelle est la vraie question ?", [
        "• Mortalité plus élevée sous IHD : inattendue face aux essais antérieurs"
        " (méta-analyse de 7 essais : RR 1,00 ; 0,92 à 1,09)",
        "• Mortalité globale élevée, proche des bras « stratégie retardée » d'AKIKI et STARRT-AKI :"
        " population différente des essais anciens",
        "• En pratique, la technique n'est pas tirée au sort : CRRT pour les plus instables, IHD à la sortie de réa",
        "• Autres options non testées : thérapies intermittentes prolongées, dialyse péritonéale",
        "• Conclusion : intégrer les techniques au fil de la trajectoire, plutôt que désigner un gagnant",
    ], """
(1:30) Palevsky déplace la question. Personne ne choisit une technique au hasard : on passe de la CRRT à l'IHD quand le patient se stabilise, ce que près de la moitié du bras CRRT a fait.
Il souligne que la mortalité d'ICRAKI ressemble à celle des patients des bras retardés d'AKIKI et STARRT-AKI : des patients qui arrivent à l'EER avec une vraie indication, donc plus graves.
Il demande une confirmation. Les chiffres de la méta-analyse sont rapportés d'après l'éditorial ; je n'ai pas relu la méta-analyse elle-même.
""", citation="Palevsky PM. N Engl J Med 2026. doi:10.1056/NEJMe2612910", size=19)

    # 14 Discussion
    text(prs, "Discussion : qu'est-ce que ça change dans notre service ?", [
        "• Patient sous noradrénaline avec indication d'EER : CRRT d'emblée, sans exception ?",
        "• Patient sans catécholamines : l'IHD reste-t-elle un choix raisonnable ?",
        "• Quand passer à l'IHD : J4, fin du choc, critères explicites ?",
        "• Ressources : machines, charge infirmière, anticoagulation citrate",
        "• Arrêt précoce sans règle prédéfinie : décision justifiée ?",
        "• Test de supériorité de la CRRT ajouté au SAP le jour de l'arrêt : qu'en penser ?",
    ], """
(2:00, puis discussion libre) Questions ouvertes pour la salle. Je propose de commencer par la troisième : notre pratique de désescalade vers l'IHD. ICRAKI ne dit rien après J3, mais la séparation des courbes coïncide avec la période des changements de technique.
Pour les deux dernières questions, inviter les membres locaux du DSMB, s'il y en a, à raconter le travail du DSMB. Le poser comme une question de transparence, pas comme une accusation.
""", citation="", size=22)

    # 15 Take-home
    T.T_conclusions(prs, "Messages clés", [
        "1.  IRA avec indication d'EER en réanimation : l'IHD de première intention n'est pas non inférieure"
        " à la CRRT sur le MAKE J90",
        "2.  Mortalité J90 plus élevée sous IHD (HR 1,30 ; 1,04 à 1,63), ampleur probablement surestimée par l'arrêt précoce",
        "3.  Aucune conclusion sur la récupération rénale ni sur la technique à utiliser après J3",
        "4.  La CRRT en première intention chez le patient grave sort renforcée ; le mécanisme reste inconnu",
    ], contact="Gaudry S, et al. N Engl J Med 2026  ·  Palevsky PM. N Engl J Med 2026")
    last_note(prs, """
(0:30) Quatre messages. Laisser cette diapositive affichée pendant la discussion.
""")

    # 16 References
    text(prs, "Références", [
        "1.  Gaudry S, Boubaya M, Louis G, et al. Intermittent or continuous renal-replacement therapy in acute"
        " kidney injury. N Engl J Med 2026 (online Oct 14). doi:10.1056/NEJMoa2608397",
        "1b. Supplementary Appendix (Tab. S1-S9, Fig. S1-S4), protocole v1.1 et v4.0, SAP v0.0 et v1.0 de [1], NEJM.org",
        "2.  Palevsky PM. Continuous or intermittent renal-replacement therapy: what is the question? N Engl J Med"
        " 2026 (online Oct 14). doi:10.1056/NEJMe2612910",
        "3.  Cités d'après [1] : KDIGO. Kidney Int Suppl 2012;2:89-115 · Vinsonneau C, et al. Lancet 2006;368:379-85"
        " · Mehta RL, et al. Kidney Int 2001;60:1154-63 · Gaudry S, et al. N Engl J Med 2016;375:122-33 (AKIKI)",
        "4.  Barbar SD, et al. N Engl J Med 2018;379:1431-42 (IDEAL-ICU) · STARRT-AKI Investigators."
        " N Engl J Med 2020;383:240-51",
        "5.  Gaudry S, et al. Crit Care 2022;26:93. doi:10.1186/s13054-022-03955-9 (AKIKI + IDEAL-ICU)"
        " · Wald R, et al. Intensive Care Med 2023;49:1305-16. doi:10.1007/s00134-023-07211-8 (STARRT-AKI)",
    ], "Les références 3 et 4 sont reprises de la bibliographie d'ICRAKI, sans relecture du texte intégral. Référence 5 : Gaudry 2022 lu en texte intégral, Wald 2023 résumé seulement.",
        citation="", size=15)

    # Annexes (after references)
    # 11b Protocol / SAP timeline
    table(prs, "Annexe : protocole et plan statistique, la chronologie",
          ["Date", "Document ou décision"], [
              ["23/01/2023", "Protocole v1.1 : supériorité testée seulement pour l'IHD (si NI) ; analyse en aveugle des groupes"],
              ["Oct. 2023", "Début des inclusions"],
              ["07/11/2024", "Protocole v3.0 : création du DSMB indépendant"],
              ["11/04/2025", "1re analyse intermédiaire (300 patients)"],
              ["29/06/2025", "SAP v0.0 : reprend le protocole (supériorité IHD seulement)"],
              ["03-09/07/2025", "2e analyse (450 patients) ; suspension des inclusions (mesure urgente de sécurité)"],
              ["15/07/2025", "Protocole v4.0 : 3e analyse ajoutée ; exigence d'analyse en aveugle supprimée"],
              ["24/11/2025", "DSMB : arrêt. Même date, SAP v0.1 : ajout du test de supériorité de la CRRT"],
              ["09/12/2025", "SAP final v1.0 signé"],
          ], """
(1:30) Le protocole et les plans statistiques sont publiés avec l'article (174 pages). Leur lecture ajoute trois éléments.
Un : le protocole initial ne prévoyait un test de supériorité que pour l'IHD, si la non-infériorité était démontrée. La branche « si la NI n'est pas démontrée, on teste la supériorité de la CRRT » apparaît dans la version 0.1 du SAP, datée du 24 novembre 2025, le jour de la recommandation d'arrêt. Le SAP final dit qu'il « formalise » une structure déjà annoncée par le protocole ; le protocole ne parle que de la supériorité de l'IHD. Sans conséquence sur le critère principal (test non significatif), mais c'est ce qui permet la phrase « associée à une mortalité plus élevée ».
Deux : le DSMB indépendant n'existe que depuis novembre 2024, un an après le début des inclusions ; au départ, c'était un comité scientifique.
Trois : la définition de l'hypotension du SAP final reste PAS < 80 mmHg ou chute > 50 mmHg ; la définition « par le traitement » de la publication est postérieure au SAP final.
Ne pas présenter cela comme une faute : c'est un problème de transparence, à poser comme question.
""", footer="SAP final : hypotension encore définie par PAS < 80 mmHg ou chute > 50 mmHg ; évaluation coût-efficacité prévue, non publiée.",
          col_w=[0.16, 0.84], row_h=Inches(0.47), font=14,
          citation=CITE + "  ·  Protocole et SAP (NEJM.org)")

    # 5b Session characteristics (Tables S3-S4)
    table(prs, "Annexe : délivrance de l'EER (Tab. S3 et S4)",
          ["Paramètre", "IHD (bras IHD)", "CRRT (bras CRRT)"], [
              ["Délai randomisation-1re séance, h", "2,3 (1,2 à 4,3)", "2,7 (1,1 à 5,0)"],
              ["Durée de séance / durée quotidienne, h", "4 (4 à 5)", "22 (13 à 24)"],
              ["Intervalle entre séances J0-J3 / après J3, j", "1 / 2", "continu"],
              ["Dose délivrée", "Kt/V 0,97 (1re), 1,10 (suivantes)", "effluent 26,5 ml/kg/h"],
              ["Ultrafiltration nette", "1,7 L/j de séance ; 375 ml/h", "1,1 L/j"],
              ["Anticoagulation : héparine / citrate / aucune", "83,0 / 2,2 / 14,8 %", "39,9 / 49,8 / 10,3 %"],
              ["Cathéter fémoral", "44,1 %", "30,2 %"],
          ], """
(1:00) Ce que le supplément apporte : des séances d'IHD de 4 heures, quotidiennes pendant les 4 premiers jours puis tous les deux jours.
Le protocole recommandait des séances de 4 à 6 heures, au moins 3 par semaine, dialysat à plus de 145 mmol/L de sodium et refroidi à 35 °C, avec une réduction de l'urée de plus de 65 % par séance. Le Kt/V mesuré, autour de 1 et sur seulement 565 séances, est en dessous de ce que cette cible implique : c'est le « légèrement sous la cible » des auteurs.
L'adhésion au dialysat refroidi et au sodium élevé n'est pas rapportée.
Côté CRRT, la dose est correcte (26,5 ml/kg/h) et la moitié des jours sous citrate.
""", footer="Médianes (IQR). Kt/V mesuré sur 565 des 1251 séances. Protocole : séances de 4 à 6 h, dialysat Na > 145 mmol/L et 35 °C, réduction de l'urée > 65 %.",
          col_w=[0.44, 0.30, 0.26], row_h=Inches(0.45), font=14,
          citation=CITE + "  ·  Supplément")

    # 8 Secondary
    table(prs, "Annexe : critères secondaires, trop peu de survivants pour le rein",
          ["Critère", "IHD", "CRRT", "Effet (IC 95 %)"], [
              ["Dépendance à l'EER J60", "7/99 (7,1 %)", "6/136 (4,4 %)", "RR 1,62 (0,57 à 4,59)"],
              ["Dépendance à l'EER J90", "2/96 (2,1 %)", "3/128 (2,3 %)", "RR 0,92 (0,17 à 5,11)"],
              ["Créatinine > 25 % de la base, J90", "37/94 (39,4 %)", "47/125 (37,6 %)", "RR 1,04 (0,73 à 1,50)"],
              ["Arrêt de l'EER à J28 (incidence cumulée)", "41,2 %", "52,7 %", "sHR 0,77 (0,61 à 0,97)"],
              ["Jours sans catécholamines à J28, médiane", "0 (0 à 24)", "3 (0 à 23)", "non testé"],
              ["DFGe à la sortie de réa, médiane", "25,2", "29,6", "diff. −2,18 (−11,0 à 6,62)"],
              ["Séjour en réa, médiane, j", "12 (4 à 20)", "13 (6 à 22)", "non testé"],
          ], """
(1:30) Le MAKE est ici surtout un critère de mortalité : 164 des 203 MAKE sous IHD sont des décès, 147 des 197 sous CRRT.
Les composantes rénales portent sur moins de 100 survivants par bras, avec des IC immenses. Les auteurs le disent : aucune conclusion possible sur les séquelles rénales.
Le sevrage plus rapide sous CRRT (sHR 0,77, Fine-Gray avec le décès en risque compétitif) est intéressant mais non ajusté pour la multiplicité.
Les tableaux secondaires ne sont pas faits pour l'inférence : les auteurs l'écrivent en note du tableau 2.
""", footer="Décès parmi les MAKE : 164/203 sous IHD, 147/197 sous CRRT. IC des critères secondaires non ajustés pour la multiplicité.",
          col_w=[0.36, 0.17, 0.17, 0.30], row_h=Inches(0.48), font=14)

    image_left(prs, "Annexe : mortalité J90 par sous-groupe (post hoc, Fig. S4)",
               FIG / "figS4_mortality_subgroups.png", [
                   "• HR ponctuel > 1 dans tous les sous-groupes",
                   "• Sans catécholamines : IHD 60,0 % vs CRRT 36,6 %",
                   "• Sans ventilation : IHD 56,1 % vs CRRT 28,9 %",
                   "• Avec catécholamines : IHD 64,4 % vs CRRT 59,9 %",
                   "• Post hoc, IC non ajustés",
               ], """
Diapositive de réserve. Lecture : comparaison IHD contre CRRT à l'intérieur de chaque sous-groupe. Sous CRRT, les patients sans amines meurent beaucoup moins que ceux sous amines (36,6 % contre 59,9 %) ; sous IHD, presque autant (60,0 % contre 64,4 %). Les plus grands écarts sont donc chez les patients les moins graves. Petits effectifs (sans ventilation : 40 et 45 patients).
""", max_w=Inches(7.3), citation=CITE + "  ·  Supplément, Figure S4")


    OUT.parent.mkdir(exist_ok=True)
    T.save_presentation(prs, str(OUT))
    n_sl, n_no = fix_app_xml(OUT)
    print(f"app.xml synced: {n_sl} slides, {n_no} notes")


if __name__ == "__main__":
    build()
