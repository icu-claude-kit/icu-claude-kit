"""Helper per generare file .excalidraw validi (apribili in Obsidian).

Uso tipico in uno script one-off:

    from excalidraw_lib import Doc
    d = Doc()
    a = d.rect(100, 100, 260, 70, "Box A", bg="#a5d8ff")
    b = d.rect(100, 220, 260, 70, "Box B", bg="#b2f2bb")
    d.arrow(a, b)                      # freccia legata, verticale
    d.save("/percorso/schema.excalidraw")

Palette morbida Excalidraw (fill): #a5d8ff blu, #b2f2bb verde, #ffc9c9 rosso,
#ffec99 giallo, #d0bfff viola, #ffffff bianco, "transparent".
"""
import json


def _seed(s):
    return abs(hash(s)) % 100000


class Doc:
    def __init__(self):
        self.el = []
        self._n = 0

    def _id(self, p):
        self._n += 1
        return f"{p}{self._n}"

    def rect(self, x, y, w, h, text="", bg="#ffffff", stroke="#1e1e1e",
             fontsize=18, bold=False):
        rid = self._id("r")
        tid = rid + "t"
        self.el.append({
            "id": rid, "type": "rectangle", "x": x, "y": y, "width": w,
            "height": h, "angle": 0, "strokeColor": stroke,
            "backgroundColor": bg, "fillStyle": "solid", "strokeWidth": 2,
            "strokeStyle": "solid", "roughness": 1, "opacity": 100,
            "groupIds": [], "frameId": None, "roundness": {"type": 3},
            "seed": _seed(rid), "version": 1, "versionNonce": 1,
            "isDeleted": False,
            "boundElements": [{"type": "text", "id": tid}] if text else [],
            "updated": 1, "link": None, "locked": False,
        })
        if text:
            self.el.append({
                "id": tid, "type": "text", "x": x + 8, "y": y + h / 2 - 12,
                "width": w - 16, "height": 24, "angle": 0, "strokeColor": stroke,
                "backgroundColor": "transparent", "fillStyle": "solid",
                "strokeWidth": 2, "strokeStyle": "solid", "roughness": 1,
                "opacity": 100, "groupIds": [], "frameId": None,
                "roundness": None, "seed": _seed(tid), "version": 1,
                "versionNonce": 1, "isDeleted": False, "boundElements": None,
                "updated": 1, "link": None, "locked": False,
                "fontSize": fontsize, "fontFamily": 1, "text": text,
                "textAlign": "center", "verticalAlign": "middle",
                "containerId": rid, "originalText": text, "lineHeight": 1.25,
            })
        return rid

    def ellipse(self, x, y, w, h, text="", bg="#ffffff", stroke="#1e1e1e",
                fontsize=18):
        rid = self.rect(x, y, w, h, text, bg, stroke, fontsize)
        self.el[-2 if text else -1]["type"] = "ellipse"
        self.el[-2 if text else -1]["roundness"] = None
        return rid

    def _box(self, rid):
        for e in self.el:
            if e["id"] == rid:
                return e
        raise KeyError(rid)

    def arrow(self, start_id, end_id, color="#1e1e1e", label=""):
        a = self._box(start_id)
        b = self._box(end_id)
        ax = a["x"] + a["width"] / 2
        ay = a["y"] + a["height"]
        bx = b["x"] + b["width"] / 2
        by = b["y"]
        aid = self._id("a")
        self.el.append({
            "id": aid, "type": "arrow", "x": ax, "y": ay + 4,
            "width": abs(bx - ax), "height": abs(by - ay - 8), "angle": 0,
            "strokeColor": color, "backgroundColor": "transparent",
            "fillStyle": "solid", "strokeWidth": 2, "strokeStyle": "solid",
            "roughness": 1, "opacity": 100, "groupIds": [], "frameId": None,
            "roundness": {"type": 2}, "seed": _seed(aid), "version": 1,
            "versionNonce": 1, "isDeleted": False, "boundElements": None,
            "updated": 1, "link": None, "locked": False,
            "points": [[0, 0], [bx - ax, by - ay - 8]], "lastCommittedPoint": None,
            "startBinding": {"elementId": start_id, "focus": 0, "gap": 4},
            "endBinding": {"elementId": end_id, "focus": 0, "gap": 4},
            "startArrowhead": None, "endArrowhead": "arrow",
        })
        if label:
            self.el.append({
                "id": aid + "l", "type": "text", "x": (ax + bx) / 2 + 6,
                "y": (ay + by) / 2 - 10, "width": 120, "height": 20, "angle": 0,
                "strokeColor": color, "backgroundColor": "transparent",
                "fillStyle": "solid", "strokeWidth": 2, "strokeStyle": "solid",
                "roughness": 1, "opacity": 100, "groupIds": [], "frameId": None,
                "roundness": None, "seed": _seed(aid + "l"), "version": 1,
                "versionNonce": 1, "isDeleted": False, "boundElements": None,
                "updated": 1, "link": None, "locked": False, "fontSize": 14,
                "fontFamily": 1, "text": label, "textAlign": "left",
                "verticalAlign": "top", "containerId": None,
                "originalText": label, "lineHeight": 1.25,
            })
        return aid

    def save(self, path):
        doc = {
            "type": "excalidraw", "version": 2,
            "source": "https://excalidraw.com", "elements": self.el,
            "appState": {"gridSize": None, "viewBackgroundColor": "#ffffff"},
            "files": {},
        }
        with open(path, "w") as f:
            json.dump(doc, f, ensure_ascii=False, indent=2)
        return path
