# SPDX-License-Identifier: EUPL-1.2
"""Assemble un outil « navigateur » (un seul fichier HTML, sans connexion) à partir de son modèle et d'un fichier d'identité.

Usage :
  python3 assembler_outil.py diagnostic-excel/modele.html diagnostic-excel/identite-neutre.json -o dist/diagnostic-excel.html
  python3 assembler_outil.py comparateur-grist-excel/modele.html mon-identite.json -o dist/comparateur-grist-excel.html

Le modèle contient :
  - {{INCLURE:chemin}}       remplacé par le contenu du fichier (chemin relatif au modèle) ;
  - {{INCLURE_B64:chemin}}   remplacé par le fichier encodé en base64 (binaire : moteur wasm) ;
  - {{CLE}}                  remplacé par la valeur « CLE » du fichier d'identité (JSON).

Contrôles : un fichier inclus qui figure dans un EMPREINTES.sha256 de son dossier doit avoir cette empreinte
(bibliothèques tierces : vérifiées à chaque assemblage) ; toute balise {{…}} restante est une erreur ; les valeurs d'identité ne doivent contenir ni guillemet droit,
ni apostrophe droite, ni chevron, ni barre oblique inversée (elles sont insérées dans du HTML et dans du JavaScript ;
utiliser l'apostrophe typographique ’) ; un fichier inclus ne doit pas contenir « </script » (il fermerait la balise).
Bibliothèque standard Python uniquement (3.9+).
"""
import argparse
import base64
import hashlib
import json
import pathlib
import re
import sys

INTERDITS = re.compile(r"[\"'<>\\]")
CSS_SUR = re.compile(r"^[-a-z0-9#:;,.()% \n]*$", re.I)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('modele')
    ap.add_argument('identite')
    ap.add_argument('-o', '--sortie', required=True)
    a = ap.parse_args()

    modele = pathlib.Path(a.modele)
    texte = modele.read_text(encoding='utf-8')
    ident = json.loads(pathlib.Path(a.identite).read_text(encoding='utf-8'))
    ident.pop('_commentaire', None)

    def verifier_empreinte(f):
        manifeste = f.parent / 'EMPREINTES.sha256'
        if not manifeste.exists():
            return
        attendues = dict(l.split()[::-1] for l in manifeste.read_text(encoding='utf-8').splitlines() if l.strip())
        if f.name in attendues and hashlib.sha256(f.read_bytes()).hexdigest() != attendues[f.name]:
            sys.exit(f'Erreur : {f.name} ne correspond pas à son empreinte (EMPREINTES.sha256). Bibliothèque modifiée ?')

    def inclure(m):
        f = (modele.parent / m.group(1)).resolve()
        verifier_empreinte(f)
        contenu = f.read_text(encoding='utf-8')
        if re.search(r'</script', contenu, re.I):
            sys.exit(f'Erreur : {f.name} contient « </script » et fermerait la balise.')
        return contenu

    def inclure_b64(m):
        f = (modele.parent / m.group(1)).resolve()
        verifier_empreinte(f)
        return base64.b64encode(f.read_bytes()).decode('ascii')

    # Les inclusions d'abord, une seule passe : le contenu inclus n'est jamais réinterprété.
    morceaux = re.split(r'(\{\{INCLURE(?:_B64)?:[^}]+\}\})', texte)
    sortie = []
    for mo in morceaux:
        m = re.fullmatch(r'\{\{INCLURE:([^}]+)\}\}', mo)
        mb = re.fullmatch(r'\{\{INCLURE_B64:([^}]+)\}\}', mo)
        if m:
            sortie.append(('brut', inclure(m)))
        elif mb:
            sortie.append(('brut', inclure_b64(mb)))
        else:
            sortie.append(('modele', mo))

    def valeur(m):
        cle = m.group(1)
        if cle not in ident:
            sys.exit(f'Erreur : la clé {cle} manque dans {a.identite}.')
        v = str(ident[cle])
        if cle.startswith('CSS_'):
            if not CSS_SUR.match(v):
                sys.exit(f'Erreur : la valeur CSS {cle} contient des caractères non autorisés.')
        elif INTERDITS.search(v):
            sys.exit(f'Erreur : la valeur {cle} contient un caractère interdit (" \' < > \\). Utiliser ’.')
        return v

    resultat = []
    for genre, mo in sortie:
        if genre == 'modele':
            mo = re.sub(r'\{\{([A-Z_]+)\}\}', valeur, mo)
            reste = re.findall(r'\{\{[^}]*\}\}', mo)
            if reste:
                sys.exit(f'Erreur : balises non remplacées : {sorted(set(reste))}')
        resultat.append(mo)

    out = pathlib.Path(a.sortie)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(''.join(resultat), encoding='utf-8')
    print(f'{out} : {out.stat().st_size // 1024} Ko')
    return 0


if __name__ == '__main__':
    sys.exit(main())
