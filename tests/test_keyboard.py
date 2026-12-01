"""Headless interaction test for the Persian keyboard patch.

Builds a small QML scene from src/mana-persian-keyboard.qmd: the INSERT block plus the three
REPLACE'd language-menu properties, mounted on a mock of the stock keyboard (insertText,
triggerBackspace, languages). Then it presses keys like a finger would.

    pip install PySide6-Essentials
    QT_QPA_PLATFORM=offscreen python tests/test_keyboard.py
"""
import json, re, sys
from pathlib import Path
from PySide6.QtCore import QUrl, Qt, QPoint, QPointF
from PySide6.QtGui import QGuiApplication
from PySide6.QtQuick import QQuickView, QQuickItem
from PySide6.QtTest import QTest

ROOT = Path(__file__).resolve().parents[1]
qmd = (ROOT / 'src/mana-persian-keyboard.qmd').read_text(encoding='utf-8')
replaced = re.findall(r'REPLACE \w+ WITH \{\n(.*?)\n        \}\n', qmd, re.S)
assert len(replaced) == 3, 'expected model/display/onSelected replacements'
insert = qmd.split('INSERT {', 1)[1].rsplit('}\nEND TRAVERSE', 1)[0]
layouts = json.loads(re.search(r'manaFarsiLayouts: (\{.*\})\n', insert).group(1))

scene = """import QtQuick
Item {
 id: root
 width: 900; height: 600
 property bool keyboardConnected: false
 property int defaultTopPadding: 24
 property alias languagePopup: _languagePopup
 property Item keyPopup: Item { visible: false }
 Item {
  id: keyboardContainer
  width: parent.width; height: 260; anchors.bottom: parent.bottom
  Item {
   id: virtualKeyboard
   anchors.fill: parent
   property int topPadding: 24
   property var languages: ["en_US", "de_DE"]
   property string language: "en_US"
   property string output: ""
   function languageName(l) { return l }
   function insertText(v, a, b) { output += v }
   function triggerBackspace() { output = output.slice(0, -1) }
   function keys() { return [] }
   Text { id: _languageText }
   Timer { id: languageLabelTimer; interval: 4000 }
   Item {
    id: _languagePopup
    anchors.fill: parent
    visible: false
    property var model
    property var display
    property int selectedIndex: -1
    signal selected(var selection)
    signal closed()
""" + "\n".join(replaced) + "\n   }\n  }\n }\n" + insert + "}\n"
probe = Path(__file__).with_name('_scene.qml'); probe.write_text(scene, encoding='utf-8')

app = QGuiApplication(sys.argv)
v = QQuickView(); v.setSource(QUrl.fromLocalFile(str(probe)))
assert not v.errors(), v.errors()
v.show(); QTest.qWait(150)
r = v.rootObject()
VK = [c for c in r.findChildren(QQuickItem) if c.property('output') is not None][0]
menu = r.property('languagePopup')
P = [c for c in r.findChildren(QQuickItem) if c.property('items') is not None and c.property('cell') is not None][0]
W, H = 900, 600; gx, gy = 8, H - 260 + 24 + 8; gw = W - 16; gh = 260 - 24 - 16; sp = 6; rh = (gh - 3 * sp) / 4
rows = layouts['letters']

def key(row, col):
    keys = rows[row]; units = sum(k.get('w', 1) for k in keys); unit = (gw - (len(keys) - 1) * sp) / units
    x = gx + sum(k.get('w', 1) * unit + sp for k in keys[:col]); w = keys[col].get('w', 1) * unit
    return QPoint(int(x + w / 2), int(gy + row * (rh + sp) + rh / 2))
def find(row, label=None, action=None):
    for i, k in enumerate(rows[row]):
        if (label and k.get('k') == label) or (action and k.get('a') == action): return key(row, i)
    raise KeyError(label or action)
def tap(p): QTest.mouseClick(v, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, p); QTest.qWait(40)
def hold(p, ms):
    QTest.mousePress(v, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, p); QTest.qWait(ms)
    QTest.mouseRelease(v, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, p); QTest.qWait(80)
def alt(i):
    c = P.property('cell'); pt = P.mapToScene(QPointF(6 + i * c + c / 2, 6 + c / 2)); return QPoint(int(pt.x()), int(pt.y()))
out = lambda: VK.property('output')

assert menu.property('model').toVariant() == ['en_US', 'de_DE', 'fa_mana']
menu.setProperty('visible', True); menu.selected.emit('fa_mana'); QTest.qWait(60)
assert r.property('manaFarsi') and not menu.property('visible')
hold(find(1, 'ا'), 500); assert P.property('visible'); tap(alt(0)); assert out() == 'آ', repr(out())
tap(find(1, 'ا')); assert out() == 'آا'
tap(find(3, action='marks')); tap(alt(1)); assert out() == 'آا\u0650', repr(out())
tap(find(3, action='marks')); tap(key(0, 11)); assert not P.property('visible') and out() == 'آا\u0650'
tap(find(3, action='zwnj')); tap(find(3, action='space')); assert out().endswith('\u200c ')
hold(find(3, '.'), 500); tap(alt(2)); assert out().endswith('؟')
hold(find(1, 'ی'), 500); tap(alt(0)); assert out().endswith('ئ')
n = len(out()); tap(find(2, action='bs')); assert len(out()) == n - 1
for _ in range(15): tap(key(0, 1))
n = len(out()); hold(find(2, action='bs'), 900); assert n - len(out()) >= 5
tap(find(3, action='enter')); assert out().endswith('\n')
tap(find(3, action='mode')); assert r.property('manaFarsiSymbols')
tap(find(3, action='lang')); assert menu.property('visible') and menu.property('selectedIndex') == 2
menu.selected.emit('en_US'); QTest.qWait(40)
assert not r.property('manaFarsi') and VK.property('language') == 'en_US'
probe.unlink()
print('All keyboard checks passed.')
