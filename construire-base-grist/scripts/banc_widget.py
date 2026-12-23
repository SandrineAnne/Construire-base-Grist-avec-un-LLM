# SPDX-License-Identifier: EUPL-1.2
"""Banc d'essai d'un widget réécrit, avec un Grist simulé complet.

Usage :
  python3 banc_widget.py widget.html Table --donnees test/donnees.json --types test/types.json
                         [--ligne ID] [--etapes ETAPE ...] [--capture page.png] [--texte 700] [--options '{}']
                         [--bloquer MOTIF ...]

Complète tester_widget.py pour les widgets de fiche et de statistiques :
  - onRecord reçoit l'enregistrement COMPLET de la ligne choisie (dates en objets Date, comme dans Grist) ;
  - onRecords avec ou sans keepEncoded et expandRefs, dans les formes relevées sur un vrai Grist (tableau de references/widgets.md) ;
  - fetchTable, setCursorPos (la fiche suit la ligne choisie), onOptions, applyUserActions (tout ou rien,
    colonne inconnue refusée) ; après une écriture, les rappels onRecord / onRecords sont relancés.
Étapes, dans l'ordre : un sélecteur CSS à cliquer, « js:code » à exécuter dans la page,
« attendre:500 » (millisecondes).
--bloquer : adresses refusées, comme sur un poste filtré (ex. --bloquer cdnjs.cloudflare.com data.geopf.fr) :
  le widget doit alors le dire et rester utilisable.
Affiche : syntaxe des scripts, erreurs JavaScript et avertissements de la console, texte visible
(--texte caractères), lignes créées ou supprimées par le widget.
Données : celles d'un prototype FICTIF exportées par exporter_donnees_test.py.
Nécessite : playwright (Chromium) et node.
"""
import argparse
import importlib.util
import json
import pathlib
import sys
import tempfile

ICI = pathlib.Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location('tester_widget', ICI / 'tester_widget.py')
tw = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tw)

SIMULATION = r'''
window.TABLE=%s; window.LIGNE=%d;
function nomLie(t,id){const L=T[t],i=L?L.id.indexOf(id):-1;if(i<0)return '';const c=Object.keys(L).find(c=>(TY[t]||{})[c]==='Text')||Object.keys(L).find(c=>typeof L[c][i]==='string');return c?L[c][i]:''}
function rec(t,id,enc,brut){const T0=T[t],i=T0.id.indexOf(id);if(i<0)return null;const r={};Object.keys(T0).forEach(c=>{let v=T0[c][i];const ty=(TY[t]||{})[c]||'';
 if(/^Ref:/.test(ty))v=!brut?nomLie(ty.slice(4),v):v?(enc?['R',ty.slice(4),v]:{tableId:ty.slice(4),rowId:v}):0;
 if(ty==='Date'&&typeof v==='number')v=enc?['d',v]:new Date(v*1000);r[c]=v});return r;}
function __rappel(){__rs.forEach(([cb,o])=>setTimeout(()=>cb(T[TABLE].id.map(id=>rec(TABLE,id,o&&o.keepEncoded,o&&o.expandRefs===false))),10));__r.forEach(cb=>setTimeout(()=>cb(rec(TABLE,LIGNE,false)),10));}
try{localStorage.setItem('guichet-unique-pem-vu','1')}catch(e){};window.grist={ready(){},onRecord(cb){__r.push(cb);setTimeout(()=>cb(rec(TABLE,LIGNE,false)),50)},
 onRecords(cb,o){__rs.push([cb,o]);setTimeout(()=>cb(T[TABLE].id.map(id=>rec(TABLE,id,o&&o.keepEncoded,o&&o.expandRefs===false))),50)},
 onOptions(cb){setTimeout(()=>cb(__opt,{accessLevel:'full'}),20)},setOptions:async()=>{},setOption:async()=>{},
 setCursorPos:async(p)=>{LIGNE=p.rowId;__r.forEach(cb=>setTimeout(()=>cb(rec(TABLE,LIGNE,false)),10))},
 selectedTable:{getTableId:async()=>TABLE},
 docApi:{fetchTable:async(n)=>{if(!T[n])throw new Error('table inconnue '+n);return JSON.parse(JSON.stringify(T[n]))},listTables:async()=>Object.keys(T),
   applyUserActions:async(a)=>{const r=await appliquerActions(a);__rappel();return r;}},
 getTable:(n)=>({})};
'''


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('widget')
    ap.add_argument('table')
    ap.add_argument('--donnees', required=True)
    ap.add_argument('--types', required=True)
    ap.add_argument('--ligne', type=int, default=0)
    ap.add_argument('--etapes', nargs='*', default=[])
    ap.add_argument('--capture')
    ap.add_argument('--texte', type=int, default=700)
    ap.add_argument('--options', default='{}')
    ap.add_argument('--bloquer', nargs='*', default=[])
    a = ap.parse_args()
    T = json.loads(pathlib.Path(a.donnees).read_text(encoding='utf-8'))
    TY = json.loads(pathlib.Path(a.types).read_text(encoding='utf-8'))
    if a.table not in T or not T[a.table]['id']:
        print(f'Table {a.table} absente ou vide dans {a.donnees}')
        return 2
    html = pathlib.Path(a.widget).read_text(encoding='utf-8')
    erreurs_syntaxe = tw.verifier_syntaxe(html)
    print('Syntaxe :', erreurs_syntaxe or 'OK')
    ligne = a.ligne or T[a.table]['id'][0]
    sim = ('<script>window.T=' + json.dumps(T, ensure_ascii=False) + ';window.TY=' + json.dumps(TY)
           + ';window.CREES=[];window.SUPPRIMES=[];window.__r=[];window.__rs=[];window.__opt=' + a.options + ';'
           + tw.ACTIONS_SIMULEES + SIMULATION % (json.dumps(a.table), ligne) + '</script>')
    page = html.replace('<script src="grist-plugin-api.js"></script>', sim)
    if page == html:
        print('La balise <script src="grist-plugin-api.js"></script> est absente du widget.')
        return 2
    if 'charset' not in page[:3000].lower():
        page = '<meta charset="utf-8">\n' + page
    tmp = pathlib.Path(tempfile.mkdtemp()) / 'widget.html'
    tmp.write_text(page, encoding='utf-8')
    from playwright.sync_api import sync_playwright
    err, cons = [], []
    with sync_playwright() as p:
        nav = p.chromium.launch()
        pg = nav.new_context(viewport={'width': 1280, 'height': 900}).new_page()
        pg.on('pageerror', lambda e: err.append(str(e)))
        pg.on('console', lambda m: cons.append(m.text) if m.type in ('error', 'warning') else None)
        for motif in a.bloquer:
            pg.route(f'**/*{motif}*/**', lambda route: route.abort())
        pg.set_default_navigation_timeout(90000)              # bibliothèque de carte servie par un CDN parfois lent
        pg.goto(tmp.as_uri(), wait_until='domcontentloaded')  # sans attendre les tuiles du fond de carte
        pg.wait_for_timeout(1800)
        for e in a.etapes:
            if e.startswith('js:'):
                pg.evaluate(e[3:])
            elif e.startswith('attendre:'):
                pg.wait_for_timeout(int(e[9:]))
            else:
                pg.click(e, timeout=10000)
            pg.wait_for_timeout(700)
        texte = pg.inner_text('body')
        crees, supprimes = pg.evaluate('[window.CREES, window.SUPPRIMES]')
        if a.capture:
            pg.screenshot(path=a.capture, full_page=True)
        nav.close()
    print('Erreurs JavaScript :', err or 'aucune')
    print('Console (erreurs, avertissements) :', cons or 'rien')
    print('Lignes créées :', json.dumps(crees, ensure_ascii=False)[:1500] if crees else 'aucune')
    print('Lignes supprimées :', supprimes or 'aucune')
    print('--- Texte visible ---')
    print(' '.join(texte.split())[:a.texte])
    return 1 if (err or erreurs_syntaxe) else 0


if __name__ == '__main__':
    sys.exit(main())
