# SPDX-License-Identifier: EUPL-1.2
"""Des plannings Excel inventés, dans les formes qu'on rencontre, tirés d'une même vérité : ce que fait chaque personne, chaque jour."""
import datetime as dt, random, pathlib, sys, json, calendar
from openpyxl import Workbook
from openpyxl.styles import PatternFill, Font, Alignment
from openpyxl.utils import get_column_letter as col
D=dt.date; MOIS='JANVIER FÉVRIER MARS AVRIL MAI JUIN JUILLET AOÛT SEPTEMBRE OCTOBRE NOVEMBRE DÉCEMBRE'.split(); L='LMMJVSD'; JO='Lundi Mardi Mercredi Jeudi Vendredi Samedi Dimanche'.split()
NOMS=['DURAND Camille','MOREAU Sacha','PETIT Lou','ROUX Charlie','GIRARD Maxime','BONNET Alix','FAURE Andrea','MERCIER Noa']
HOR={'M':('Matin bassin',[(6.5,13.5)]),'S':('Soir bassin',[(13.5,21)]),'J':('Journée accueil',[(8.5,12),(13,17.5)]),'W':('Week-end',[(9,13),(14,18)])}
COUL={'M':'9BD0D9','S':'5FA9B6','J':'EDD48F','W':'F0A78F','CA':'C6E0B4','AM':'D9D9D9','R':'F2F2F2','F':'7F7F7F'}
def verite(debut,fin,n=8,graine=1):
    h=random.Random(graine); V={}
    A=[['M','M','M','J','J','',''],['','','S','S','S','W','W'],['M','M','','S','S','W',''],['J','J','J','J','','','W'],['S','S','M','M','','W',''],['','J','J','M','M','','W'],['J','J','J','J','J','',''],['M','','M','','M','W','W']]
    B=[[x if random.Random(i*7+k).random()>.25 else ('' if x else 'J') for k,x in enumerate(s)] for i,s in enumerate(A)]; ETE=[['W','W','W','W','','',''] if i%2 else ['','','','W','W','W','W'] for i in range(n)]
    d=debut
    while d<=fin:
        t=ETE if d.month in(7,8) else B if (d.isocalendar()[1]%5==0) else A
        for i in range(n): V[i,d]=t[i][d.weekday()] or 'R'
        d+=dt.timedelta(1)
    for i in range(n):
        for _ in range(3):
            a=debut+dt.timedelta(h.randrange((fin-debut).days-12)); a-=dt.timedelta(a.weekday())
            for k in range(h.choice((5,7,12))):
                if (i,a+dt.timedelta(k)) in V and V[i,a+dt.timedelta(k)]!='R': V[i,a+dt.timedelta(k)]='CA'
        for _ in range(2):
            a=debut+dt.timedelta(h.randrange((fin-debut).days-5))
            for k in range(h.choice((1,3))):
                if (i,a+dt.timedelta(k)) in V and V[i,a+dt.timedelta(k)] not in('R','CA'): V[i,a+dt.timedelta(k)]='AM'
        for _ in range(6):
            a=debut+dt.timedelta(h.randrange((fin-debut).days)); 
            if V[i,a] not in('CA','AM'): V[i,a]=h.choice('MSJWR')
    for f in (D(debut.year,5,1),D(debut.year,12,25)):
        for i in range(n):
            if (i,f) in V: V[i,f]='F'
    return V
duree=lambda c: sum(b-a for a,b in HOR[c][1]) if c in HOR else 0
def jours(a,b):
    while a<=b: yield a; a+=dt.timedelta(1)
rempl=lambda c: PatternFill('solid',fgColor=COUL[c])
def legende(ws,r=1,c=1,coul=False):
    for k,t in [(k,v[0]+' '+' / '.join(f'{h(x)}-{h(y)}' for x,y in v[1])) for k,v in HOR.items()]+[('CA','Congé annuel'),('AM','Arrêt maladie'),('F','Férié'),('R','Repos')]:
        ws.cell(r,c,None if coul else k).fill=rempl(k); ws.cell(r,c+1,t); r+=1
h=lambda x: f'{int(x)}h{round(x%1*60):02d}' if x%1 else f'{int(x)}h'
def mensuel(V,f,n=8):
    """A : une feuille par mois, une ligne par agent, des codes, une légende à part, un total."""
    wb=Workbook(); wb.remove(wb.active); an=min(d for _,d in V).year
    for m in range(1,13):
        ws=wb.create_sheet(MOIS[m-1].capitalize()); ws['A1']=f'PLANNING {MOIS[m-1]} {an}, centre aquatique et noms inventés'; ws['A1'].font=Font(bold=True); ws.merge_cells('A1:K1'); N=calendar.monthrange(an,m)[1]; ws['A4']='Agents'; ws['B4']='Temps'
        for j in range(1,N+1): d=D(an,m,j); ws.cell(3,j+2,L[d.weekday()]); ws.cell(4,j+2,j); [ws.cell(r,j+2).__setattr__('fill',PatternFill('solid',fgColor='DDDDDD')) for r in (3,4) if d.weekday()>4]
        ws.cell(4,N+3,'Total heures')
        for i in range(n):
            ws.cell(5+i,1,NOMS[i]); c=ws.cell(5+i,2,1 if i%3 else .8); c.number_format='0%'
            for j in range(1,N+1):
                c=V[i,D(an,m,j)]; x=ws.cell(5+i,j+2,None if c=='R' else c)
                if c!='R': x.fill=rempl(c)
            ws.cell(5+i,N+3,sum(duree(V[i,D(an,m,j)]) for j in range(1,N+1)))
        ws.cell(6+n,1,'Effectif du jour'); [ws.cell(6+n,j+2,sum(1 for i in range(n) if V[i,D(an,m,j)] in HOR)) for j in range(1,N+1)]
    legende(wb.create_sheet('Légende')); wb.save(f)
def couleurs(V,f,n=8):
    """B : l'année en colonne, les agents en tête, rien que des couleurs."""
    wb=Workbook(); ws=wb.active; ws.title='Année'; ws['B1']='Office de tourisme'; ws['B3']='Date'
    for i in range(n): ws.cell(3,3+i,NOMS[i])
    for k,d in enumerate(sorted({d for _,d in V})):
        c=ws.cell(4+k,2,d); c.number_format='dddd d mmmm yyyy'; ws.cell(4+k,1,L[d.weekday()])
        for i in range(n):
            if V[i,d]!='R': ws.cell(4+k,3+i).fill=rempl(V[i,d])
    legende(ws,4,3+n+2,True); wb.save(f)
def hebdo(V,f,n=8,semaines=20):
    """C : une feuille par semaine, quatre colonnes par jour : arrivée, départ, arrivée, départ."""
    wb=Workbook(); wb.remove(wb.active); deb=min(d for _,d in V); deb-=dt.timedelta(deb.weekday())
    for w in range(semaines):
        l=deb+dt.timedelta(7*w); ws=wb.create_sheet(f'S{l.isocalendar()[1]}'); ws['A1']=f'Semaine du {l:%d/%m/%Y} au {l+dt.timedelta(6):%d/%m/%Y}'; ws['A2']='Nom'
        for j in range(7):
            ws.cell(2,2+4*j,JO[j]); ws.merge_cells(start_row=2,start_column=2+4*j,end_row=2,end_column=5+4*j)
            for k,t in enumerate(('Arrivée','Départ','Arrivée','Départ')): ws.cell(3,2+4*j+k,t)
        for i in range(n):
            ws.cell(4+i,1,NOMS[i])
            for j in range(7):
                d=l+dt.timedelta(j); c=V.get((i,d))
                if c is None: continue
                if c in HOR:
                    for k,x in enumerate(sum(HOR[c][1],())): y=ws.cell(4+i,2+4*j+k,dt.time(int(x),round(x%1*60))); y.number_format='hh:mm'
                elif c!='R': ws.cell(4+i,2+4*j,c); ws.merge_cells(start_row=4+i,start_column=2+4*j,end_row=4+i,end_column=5+4*j)
    wb.save(f)
def annee(V,f,n=8):
    """D : toute l'année sur une ligne, mois fusionnés au-dessus, sans année écrite, congés fusionnés, horaires écrits en clair, deux lignes par agent."""
    wb=Workbook(); ws=wb.active; ws.title='Planning'; T=sorted({d for _,d in V}); ws['A2']='Nom'; ws['B2']=''; a=3
    for m in sorted({(d.year,d.month) for d in T}):
        X=[d for d in T if (d.year,d.month)==m]; ws.cell(1,a,MOIS[m[1]-1]); ws.merge_cells(start_row=1,start_column=a,end_row=1,end_column=a+len(X)-1); a+=len(X)
    for k,d in enumerate(T): ws.cell(2,3+k,L[d.weekday()]); ws.cell(3,3+k,d.day)
    for i in range(n):
        r=4+2*i; ws.cell(r,1,NOMS[i]); ws.merge_cells(start_row=r,start_column=1,end_row=r+1,end_column=1); ws.cell(r,2,'Matin'); ws.cell(r+1,2,'Après-midi'); k=0
        while k<len(T):
            c=V[i,T[k]]
            if c=='CA':
                z=k
                while z+1<len(T) and V[i,T[z+1]]=='CA': z+=1
                ws.cell(r,3+k,'congés'); ws.merge_cells(start_row=r,start_column=3+k,end_row=r+1,end_column=3+z); k=z+1; continue
            if c in HOR:
                P=HOR[c][1]; ws.cell(r,3+k,f'{h(P[0][0])}-{h(P[0][1])}'); 
                if len(P)>1: ws.cell(r+1,3+k,f'{h(P[1][0])}-{h(P[1][1])}')
            elif c=='AM': ws.cell(r,3+k,'Maladie'); ws.cell(r+1,3+k,'Maladie')
            elif c=='F': ws.cell(r,3+k,'Férié')
            else: ws.cell(r,3+k,'RH'); ws.cell(r+1,3+k,'RH')
            k+=1
    wb.save(f)
def roulement(f,n=6):
    """E : une semaine type par feuille, sans aucune date."""
    wb=Workbook(); wb.remove(wb.active); V={}
    for t,g in (('Semaine scolaire',3),('Petites vacances',4)):
        ws=wb.create_sheet(t); ws['A1']='Agent'; h2=random.Random(g)
        for j in range(7): ws.cell(1,2+j,JO[j])
        for i in range(n):
            ws.cell(2+i,1,NOMS[i])
            for j in range(7):
                c=h2.choice(['M','S','J','R','R']); V[t,i,j]=c; ws.cell(2+i,2+j,'Repos' if c=='R' else ' / '.join(f'{h(x)} à {h(y)}' for x,y in HOR[c][1]))
    wb.save(f); return V
def durees(V,f,n=8):
    """G : des durées (7, 7,5), un code sans légende, des titres de rubrique, une ligne vide, un total par mois, jours « lun 4 »."""
    wb=Workbook(); wb.remove(wb.active)
    for m in (1,2,3):
        ws=wb.create_sheet(f'{MOIS[m-1][:4].lower()} 27'); N=calendar.monthrange(2027,m)[1]; ws['A1']='Nom'; ws['B1']='Prénom'
        for j in range(1,N+1): ws.cell(1,2+j,f'{JO[D(2027,m,j).weekday()][:3].lower()} {j}')
        ws.cell(1,N+3,'Total'); r=2
        for i in range(n):
            if i==0: ws.cell(r,1,'BASSIN'); r+=1
            if i==4: r+=1; ws.cell(r,1,'ACCUEIL'); r+=1
            a,b=NOMS[i].split(' '); ws.cell(r,1,a); ws.cell(r,2,b)
            for j in range(1,N+1):
                c=V[i,D(2027,m,j)]; x={'M':7,'S':7.5,'J':8,'W':'P','CA':'C','AM':'M','R':None,'F':'JF'}[c]; ws.cell(r,2+j,x)
            ws.cell(r,N+3,sum(duree(V[i,D(2027,m,j)]) for j in range(1,N+1))); r+=1
        ws.cell(r+1,1,'P : permanence week-end')
    wb.save(f)
