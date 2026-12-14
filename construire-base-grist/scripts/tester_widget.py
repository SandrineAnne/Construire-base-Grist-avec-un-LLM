# SPDX-License-Identifier: EUPL-1.2
"""Teste un widget Grist (Widget Creator) dans un vrai navigateur, avec un Grist simulé.

Usage :
  python3 tester_widget.py widget.html donnees.json [--ancien] [--navigateur firefox] [--capture sortie.png]
                           [--cliquer SELECTEUR ...] [--attendre SELECTEUR] [--pdf fichier.pdf]

- donnees.json : {"NomTable": {"id": [1, 2], "Colonne": [...]}, ...} au format de fetchTable
  (références = identifiants, dates = secondes, pièces jointes = ["L", id]).
  "_grist_Attachments" peut fournir les noms de fichiers ; la ligne sélectionnée est la première.
- --ancien : retire les fonctions récentes du navigateur (assets/navigateur_ancien.js), comme sur des postes non à jour.
- --navigateur : chromium (Edge, Chrome), firefox ou webkit (moteur de Safari).
- --pdf : fichier renvoyé quand le widget télécharge une pièce jointe.
- --cliquer : sélecteurs CSS cliqués dans l'ordre (ex. "[data-pj]" puis "#enregistrer").
- Le Grist simulé garde les écritures : après une création, fetchTable et onRecords voient la nouvelle ligne
  (utile pour tester un formulaire qui enregistre puis affiche ce qu'il a enregistré).
  docApi.applyUserActions est simulé de même (tout ou rien, colonne inconnue refusée comme dans Grist).

Affiche : erreurs JavaScript, syntaxe de chaque bloc <script> (node --check), texte visible,
lignes que le widget aurait créées ou supprimées. Code de sortie 1 en cas d'erreur.
Nécessite : playwright (Chromium) et node.
"""
import argparse
import json
import pathlib
import re
import subprocess
import sys
import tempfile

ICI = pathlib.Path(__file__).resolve().parent

# applyUserActions simulé : les actions modifient les tables simulées comme getTable().create/update/destroy,
# tout ou rien comme dans Grist, et une colonne inconnue est refusée (Grist refuserait l'écriture).
# Actions reconnues : AddRecord, BulkAddRecord, UpdateRecord, BulkUpdateRecord, RemoveRecord, BulkRemoveRecord.
ACTIONS_SIMULEES = r"""
window.appliquerActions = async (actions) => {
  const avant = JSON.stringify(window.T), res = [];
  const tab = (n) => { if (!window.T[n]) throw new Error('table inconnue ' + n); return window.T[n]; };
  const pos = (t, n, id) => { const i = t.id.indexOf(id); if (i < 0) throw new Error('ligne ' + id + ' inconnue dans ' + n); return i; };
  const colonne = (t, n, c) => { if (!(c in t)) throw new Error('colonne inconnue ' + n + '.' + c); };
  const ajouter = (n, f) => { const t = tab(n); Object.keys(f).forEach((c) => colonne(t, n, c)); const id = Math.max(0, ...t.id) + 1;
    Object.keys(t).forEach((c) => t[c].push(c === 'id' ? id : (c in f ? f[c] : null))); CREES.push([n, f]); return id; };
  const modifier = (n, id, f) => { const t = tab(n), i = pos(t, n, id); Object.keys(f).forEach((c) => { colonne(t, n, c); t[c][i] = f[c]; }); CREES.push([n + ' (maj)', { id, fields: f }]); };
  const retirer = (n, id) => { const t = tab(n), i = pos(t, n, id); Object.keys(t).forEach((c) => t[c].splice(i, 1)); SUPPRIMES.push([n, id]); };
  const lignes = (ids, cols) => ids.map((id, k) => [id, Object.fromEntries(Object.keys(cols).map((c) => [c, cols[c][k]]))]);
  try {
    for (const [type, n, a, b] of actions) {
      if (type === 'AddRecord') res.push(ajouter(n, b || {}));
      else if (type === 'BulkAddRecord') res.push(lignes(a, b || {}).map(([, f]) => ajouter(n, f)));
      else if (type === 'UpdateRecord') res.push(modifier(n, a, b || {}));
      else if (type === 'BulkUpdateRecord') res.push(lignes(a, b || {}).forEach(([id, f]) => modifier(n, id, f)));
      else if (type === 'RemoveRecord') res.push(retirer(n, a));
      else if (type === 'BulkRemoveRecord') res.push(a.forEach((id) => retirer(n, id)));
      else throw new Error('action non simulée : ' + type);
    }
  } catch (e) { window.T = JSON.parse(avant); throw e; }
  if (typeof __rappel === 'function') __rappel();
  return { retValues: res };
};
"""


def verifier_syntaxe(html: str) -> list[str]:
    erreurs = []
    blocs = [b for a, b in re.findall(r'<script([^>]*)>(.*?)</script>', html, flags=re.S) if 'src=' not in a and b.strip()]
    for i, b in enumerate(blocs):
        with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8') as f:
            f.write(b)
        r = subprocess.run(['node', '--check', f.name], capture_output=True, text=True)
        if r.returncode:
            erreurs.append(f'bloc {i + 1} : {r.stderr.strip()[:300]}')
    return erreurs


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('widget')
    ap.add_argument('donnees')
    ap.add_argument('--ancien', action='store_true')
    ap.add_argument('--capture')
    ap.add_argument('--cliquer', nargs='*', default=[])
    ap.add_argument('--attendre')
    ap.add_argument('--pdf')
    ap.add_argument('--compter', help='sélecteur CSS dont le nombre d\'éléments est affiché (ex. .anom)')
    ap.add_argument('--navigateur', default='chromium', choices=['chromium', 'firefox', 'webkit'], help='moteur : chromium (Edge, Chrome), firefox, webkit (Safari)')
    a = ap.parse_args()

    html = pathlib.Path(a.widget).read_text(encoding='utf-8')
    syntaxe = verifier_syntaxe(html)
    print('Syntaxe :', 'OK' if not syntaxe else '\n  '.join(['ERREURS'] + syntaxe))
    tables = json.loads(pathlib.Path(a.donnees).read_text(encoding='utf-8'))
    premier = None
    for nom, t in tables.items():
        if not nom.startswith('_') and t.get('id'):
            premier = t['id'][0]
            break
    # Grist simulé AVEC MÉMOIRE : les créations, mises à jour et suppressions modifient les tables,
    # fetchTable renvoie l'état à jour et onRecords est rappelé, comme dans Grist.
    simulation = ('<script>window.T=' + json.dumps(tables, ensure_ascii=False) + ';window.CREES=[];window.SUPPRIMES=[];window.__cb=[];'
                  + ACTIONS_SIMULEES +
                  'function __rappel(){__cb.forEach(f=>setTimeout(()=>f([]),10));}'
                  'try{localStorage.setItem("guichet-unique-pem-vu","1")}catch(e){};window.grist={ready(){},onRecord(cb){setTimeout(()=>cb({id:' + json.dumps(premier) + '}),50)},'
                  'onRecords(cb){__cb.push(cb);setTimeout(()=>cb([]),50)},onOptions(){},setOption(){},setCursorPos(){},'
                  'docApi:{fetchTable:async(n)=>{if(!T[n])throw new Error("table inconnue "+n);return JSON.parse(JSON.stringify(T[n]))},'
                  'applyUserActions:appliquerActions,'
                  'getAccessToken:async()=>({token:"x",baseUrl:"https://grist.simule/api/docs/d"})},'
                  'getTable:(n)=>({'
                  'create:async(r)=>{const a=Array.isArray(r)?r:[r];const t=T[n]=T[n]||{id:[]};const ids=a.map(x=>{const id=Math.max(0,...t.id)+1;t.id.push(id);'
                  'Object.keys(t).forEach(c=>{if(c!=="id")t[c].push(c in x.fields?x.fields[c]:null)});Object.keys(x.fields).forEach(c=>{if(!(c in t)){t[c]=t.id.map(()=>null);t[c][t.id.length-1]=x.fields[c]}});return id});'
                  'CREES.push([n,r]);__rappel();return Array.isArray(r)?ids.map(id=>({id})):{id:ids[0]}},'
                  'update:async(r)=>{const a=Array.isArray(r)?r:[r];const t=T[n];a.forEach(x=>{const i=t.id.indexOf(x.id);if(i<0)return;Object.keys(x.fields).forEach(c=>{if(!(c in t))t[c]=t.id.map(()=>null);t[c][i]=x.fields[c]})});CREES.push([n+" (maj)",r]);__rappel()},'
                  'destroy:async(ids)=>{ids=Array.isArray(ids)?ids:[ids];const t=T[n];ids.forEach(id=>{const i=t.id.indexOf(id);if(i>=0)Object.keys(t).forEach(c=>t[c].splice(i,1))});SUPPRIMES.push([n,ids]);__rappel()}})};</script>')
    page_html = html.replace('<script src="grist-plugin-api.js"></script>', simulation)
    # Grist sert le widget en UTF-8 ; un fichier local sans déclaration serait lu autrement par Safari (WebKit)
    if 'charset' not in page_html[:2000].lower():
        page_html = '<meta charset="utf-8">\n' + page_html
    tmp = pathlib.Path(tempfile.mkdtemp()) / 'widget.html'
    tmp.write_text(page_html, encoding='utf-8')

    from playwright.sync_api import sync_playwright
    erreurs = []
    with sync_playwright() as p:
        nav = getattr(p, a.navigateur).launch()
        # ignore_https_errors : certains environnements de test (proxy d'entreprise) ne sont pas reconnus par Firefox
        page = nav.new_context(viewport={'width': 1280, 'height': 900}, ignore_https_errors=True).new_page()
        page.on('pageerror', lambda e: erreurs.append(str(e)))
        page.set_default_navigation_timeout(90000)            # bibliothèque de carte servie par un CDN parfois lent
        if a.ancien and a.navigateur == 'chromium':
            page.add_init_script((ICI.parent / 'assets' / 'navigateur_ancien.js').read_text(encoding='utf-8'))
        if a.pdf:
            octets = pathlib.Path(a.pdf).read_bytes()
            page.route('https://grist.simule/**', lambda r: r.fulfill(status=200, body=octets, headers={'Content-Type': 'application/pdf', 'Access-Control-Allow-Origin': '*'}))
        page.goto(tmp.as_uri(), wait_until='domcontentloaded')   # sans attendre les tuiles du fond de carte : un serveur de tuiles lent ne fait pas échouer le test
        page.wait_for_timeout(1500)
        for sel in a.cliquer:
            page.click(sel, timeout=30000)
            page.wait_for_timeout(1500)
        if a.attendre:
            page.wait_for_selector(a.attendre, timeout=30000)
        texte = page.inner_text('body')
        nombre = page.locator(a.compter).count() if a.compter else None
        crees, supprimes = page.evaluate('CREES'), page.evaluate('SUPPRIMES')
        if a.capture:
            page.screenshot(path=a.capture, full_page=True)
        nav.close()
    print('Erreurs JavaScript :', 'aucune' if not erreurs else erreurs)
    print('Texte visible (début) :', ' '.join(texte.split())[:600])
    if a.compter:
        print(f'Éléments « {a.compter} » :', nombre)
    print('Lignes créées :', json.dumps(crees, ensure_ascii=False)[:800] if crees else 'aucune')
    if supprimes:
        print('Lignes supprimées :', supprimes)
    return 1 if (erreurs or syntaxe) else 0


if __name__ == '__main__':
    sys.exit(main())
