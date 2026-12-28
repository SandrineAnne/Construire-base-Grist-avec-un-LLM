# SPDX-License-Identifier: EUPL-1.2
"""Fabrique la fiche d'une page (A4) remise aux agents qui utiliseront la base : à quoi elle sert, « je veux… → je clique sur… »,
ce que disent les couleurs, trois réflexes, qui appeler. Tout vient du fichier de la base : la fiche parle les mots du guichet.

Usage :
  python3 fiche_utilisateur.py ../assets/bases-types/subventions.json -o fiche-subventions.html
          [--adresse "https://grist.exemple.fr/…"] [--contact "Prénom, poste 1234"]

La page s'ouvre dans le navigateur : cliquer sur un texte pour le corriger, puis « Imprimer » (ou enregistrer en PDF) ou
« Enregistrer la fiche ». Ne jamais y mettre de données réelles. Bibliothèque standard Python uniquement.
"""
import argparse
import html
import json
import pathlib
import re
import sys

FONDS = {'rouge': ('#fde2e2', '#8a1c13'), 'orange': ('#ffe8cc', '#7a3e00'), 'jaune': ('#fff4c2', '#5c4a00'), 'vert': ('#dcf3e3', '#1d5c33'),
         'bleu': ('#dfeafc', '#1f3a5f'), 'gris': ('#e8eaf0', '#3d4456')}
PAGE = """<!doctype html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<title>{titre} : la fiche</title>
<style>
@page{{size:A4;margin:13mm}}
*{{box-sizing:border-box}}
body{{margin:0;background:#eef1f6;font:11pt/1.38 Arial,Helvetica,sans-serif;color:#1d2433}}
.outils{{max-width:210mm;margin:12px auto;display:flex;flex-wrap:wrap;gap:10px;align-items:center;font-size:10.5pt}}
.outils button{{font:inherit;font-weight:700;padding:7px 13px;border:2px solid #1f3a5f;border-radius:6px;background:#fff;color:#1f3a5f;cursor:pointer}}
.outils button.p{{background:#1f3a5f;color:#fff}}
main{{width:210mm;max-width:100%;min-height:297mm;margin:0 auto 20px;background:#fff;padding:13mm;box-shadow:0 1px 8px #0002}}
h1{{font-size:20pt;line-height:1.15;color:#1f3a5f;margin:0 0 3mm;border-bottom:3px solid #5b9bd5;padding-bottom:2mm}}
h2{{font-size:13pt;color:#1f3a5f;margin:5mm 0 1.5mm}}
p{{margin:0 0 1.5mm}}
.ouvrir{{border-left:5px solid #5b9bd5;background:#f4f8fd;padding:2.5mm 4mm}}
table{{width:100%;border-collapse:collapse}}
th{{text-align:left;font-size:10pt;color:#4d556a;font-weight:400;padding:0 2mm 1mm 0}}
td{{border-top:1px solid #d9dee8;padding:1.5mm 2mm 1.5mm 0;vertical-align:top}}
td:last-child{{font-weight:700;color:#1f3a5f;white-space:nowrap}}
.c{{display:inline-block;border-radius:4px;padding:.5mm 2.5mm;margin:0 1mm 1.2mm 0}}
ol{{margin:0;padding-left:6mm}}li{{margin:0 0 1mm}}
.aide{{margin-top:5mm;border:2px solid #1f3a5f;border-radius:6px;padding:3mm 4mm}}
[contenteditable]:focus{{outline:2px solid #5b9bd5;outline-offset:2px}}
@media print{{body{{background:#fff}}.outils{{display:none}}main{{width:auto;min-height:0;margin:0;padding:0;box-shadow:none}}}}
</style></head><body>
<div class="outils"><button type="button" class="p" id="imprimer">Imprimer</button><button type="button" id="garder">Enregistrer la fiche</button><span id="dit" role="status">Cliquer sur un texte pour le corriger.</span></div>
<main contenteditable="true" spellcheck="true" aria-label="Fiche modifiable">
{corps}
</main>
<script>
document.getElementById('imprimer').addEventListener('click',function(){{window.print();}});
document.getElementById('garder').addEventListener('click',function(){{
  var u=URL.createObjectURL(new Blob(['<!doctype html>\\n'+document.documentElement.outerHTML],{{type:'text/html'}})),a=document.createElement('a');
  a.href=u;a.download={fichier};a.click();setTimeout(function(){{URL.revokeObjectURL(u);}},1500);document.getElementById('dit').textContent='Fiche enregistrée dans les téléchargements.';
}});
</script></body></html>
"""


def fiche(base, adresse, contact):
    e = lambda s: html.escape(str(s))
    nom = re.sub(r'\s*\(démo\)$', '', base['base'])
    g = next((w['config'] for w in base.get('widgets', []) if w.get('modele') == 'guichet.html'), None)
    c = [f'<h1>{e(nom)}</h1>', f'<p>{e(base.get("resume", ""))}</p>',
         f'<p class="ouvrir"><b>Ouvrir la base :</b> {e(adresse)}<br>Ajouter cette page aux favoris : tout part de la première page du menu'
         + (', le <b>guichet</b>.</p>' if g else f', « {e(base["widgets"][0]["page"])} ».</p>' if base.get('widgets') else '.</p>')]
    if g:
        noms = {a['id']: a['libelle'] for a in g['actions']}
        l = [(s['quand'], noms[s['action']]) for s in g['debut']['situations']][:7]
        c += ['<h2>Ce qui arrive, et où cliquer</h2>', '<table><thead><tr><th>Quand…</th><th>… au guichet, cliquer sur</th></tr></thead><tbody>',
              *[f'<tr><td>{e(q)}</td><td>{e(a)}</td></tr>' for q, a in l], '</tbody></table>']
    else:
        c += ['<h2>Pour commencer</h2>', '<ol>', *[f'<li>{e(x)}</li>' for x in base.get('a_essayer', [])], '</ol>']
    vus, puces = set(), []
    for t in base['tables']:
        for k in t['colonnes']:
            for v, teinte in (k.get('couleurs') or {}).items():
                if k.get('formule') and v not in vus and teinte in ('rouge', 'orange', 'vert'):
                    vus.add(v); puces.append((('rouge', 'orange', 'vert').index(teinte), v, teinte))
    if puces:
        une = lambda n: ' '.join(f'<span class="c" style="background:{FONDS[t][0]};color:{FONDS[t][1]}">{e(v)}</span>' for i, v, t in puces if i == n)
        c += ['<h2>Ce que disent les couleurs</h2>', *[f'<p><b>{lib} :</b> {une(n)}</p>' for n, lib in enumerate(('À traiter tout de suite', 'À surveiller', 'Rien à faire')) if une(n)],
              '<p>Ces mentions se calculent toutes seules : il n’y a jamais à les changer à la main.</p>']
    c += ['<h2>Trois réflexes</h2>', '<ol><li><b>Chercher avant de saisir.</b> ' + ('La recherche du guichet comprend les mots sans accent ni majuscule ; une chose déjà enregistrée est refusée.' if g else 'La même chose n’est à enregistrer qu’une fois.') + '</li>'
          '<li><b>Une erreur ? Ctrl+Z</b> annule la dernière saisie. Ne rien effacer dans le doute : demander.</li>'
          '<li><b>Écrire le strict nécessaire.</b> Aucune remarque sur une personne, aucune information de santé dans une zone de texte.</li></ol>',
          f'<p class="aide"><b>Une question, un blocage, une idée :</b> {e(contact)}<br>' + ('Le bouton « ? Prise en main » du guichet montre chaque zone de l’écran ; « Une question ? » répond et ouvre la bonne page.' if g else 'Dire ce qui était affiché et ce qui était attendu.') + '</p>']
    fichier = json.dumps('fiche-' + re.sub(r'[^a-z0-9]+', '-', nom.lower().translate(str.maketrans('àâäéèêëîïôöùûüç', 'aaaeeeeiioouuuc'))).strip('-') + '.html')
    return PAGE.format(titre=e(nom), corps='\n'.join(c), fichier=fichier)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('base'); ap.add_argument('-o', '--sortie', required=True)
    ap.add_argument('--adresse', default='[adresse de la base à compléter]'); ap.add_argument('--contact', default='[nom et téléphone du gestionnaire à compléter]')
    a = ap.parse_args()
    pathlib.Path(a.sortie).write_text(fiche(json.loads(pathlib.Path(a.base).read_text(encoding='utf-8')), a.adresse, a.contact), encoding='utf-8')
    print(f'{a.sortie} : à ouvrir dans le navigateur, corriger, imprimer.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
