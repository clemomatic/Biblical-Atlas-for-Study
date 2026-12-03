"""Consultation-first native Atlas layout. Existing callbacks and mounted components are kept."""
def patch_consultation(bundle: bytes) -> bytes:
    s=bundle.decode()
    def once(old,new):
        nonlocal s
        if s.count(old)!=1:
            raise ValueError(f'Consultation anchor count {s.count(old)}: {old[:120]}')
        s=s.replace(old,new,1)
    # Keep only useful context. The existing external Atlas header already identifies the space.
    once('className:"atlas-vault-context",children:[I.jsx("span",{className:"atlas-vault-monogram"',
         'className:"atlas-vault-context","data-jwsd-selection":l?"yes":"no",children:[I.jsx("span",{className:"atlas-vault-monogram"')
    once('children:l?l.title:"Chaque découverte peut devenir une piste."',
         'children:l?l.title:"Choisis un personnage, un lieu ou un événement."')
    once('I.jsx("span",{children:"Note d’étude"})]}),l&&I.jsxs("button",{type:"button",className:"atlas-vault-button",onClick:()=>t.editEntity(l),children:[I.jsx(JE,{size:16}),I.jsx("span",{children:"Modifier"})]}),',
         'I.jsx("span",{children:"Ouvrir la note d’étude"})]}),')
    # The active editing stop control stays visible even when the advanced disclosure is closed.
    old='f==="map"&&I.jsx("button",{type:"button",className:\x60atlas-vault-button \x24{D?"is-active":""}\x60,"aria-label":D?"Terminer la modification de la carte":"Modifier la carte","aria-pressed":D,onClick:()=>{R(de=>!de),p(!1)},children:I.jsx(q6,{size:16})}),I.jsx("button",{type:"button",className:"atlas-vault-button","aria-label":"Gérer toutes les fiches",title:"Gérer toutes les fiches",onClick:t.manageAtlas,children:I.jsx($6,{size:16})}),I.jsx("button",{type:"button",className:"atlas-vault-button","aria-label":"Cartes hors connexion",title:"Cartes hors connexion",onClick:t.openMapDownloads,children:I.jsx(nw,{size:16})})'
    new='D&&f==="map"&&I.jsxs("button",{type:"button",className:"atlas-vault-button is-active",onClick:()=>R(!1),children:[I.jsx(q6,{size:16}),"Terminer l’édition"]}),I.jsxs("details",{className:"jwsd-atlas-advanced",children:[I.jsx("summary",{children:"Outils avancés"}),I.jsxs("div",{className:"jwsd-atlas-advanced-list",children:[l&&I.jsxs("button",{type:"button",className:"atlas-vault-button",onClick:()=>t.editEntity(l),children:[I.jsx(JE,{size:16}),"Modifier cette fiche"]}),f==="map"&&!D&&I.jsxs("button",{type:"button",className:"atlas-vault-button",onClick:()=>{R(!0),p(!1)},children:[I.jsx(q6,{size:16}),"Modifier la carte"]}),I.jsxs("button",{type:"button",className:"atlas-vault-button",onClick:t.manageAtlas,children:[I.jsx($6,{size:16}),"Gérer toutes les fiches"]}),I.jsxs("button",{type:"button",className:"atlas-vault-button",onClick:t.openMapDownloads,children:[I.jsx(nw,{size:16}),"Cartes hors connexion"]})]})]})'
    once(old,new)
    # Collapse the age utility by default, keeping the component mounted and its local state intact.
    old='f==="timeline"&&I.jsx(R8,{date:le,ages:be,people:n.atlas.dataset.people,selection:l,pinned:U!==null,onDate:O,onFollow:()=>O(null),onPerson:de=>t.openEntity(\x60person:\x24{de}\x60)})'
    new='f==="timeline"&&I.jsxs("details",{className:"jwsd-atlas-age-disclosure",children:[I.jsxs("summary",{children:["Calculer les âges · ",le.label,U!==null?" · date fixée":""]}),I.jsx(R8,{date:le,ages:be,people:n.atlas.dataset.people,selection:l,pinned:U!==null,onDate:O,onFollow:()=>O(null),onPerson:de=>t.openEntity(\x60person:\x24{de}\x60)})]})'
    once(old,new)
    # Clarify selection actions without changing note links, investigation state or callbacks.
    once('I.jsx("span",{children:"Relier"})]}),I.jsxs("button",{type:"button",onClick:ie',
         'I.jsx("span",{children:"Relier une note"})]}),I.jsxs("button",{type:"button",onClick:ie')
    once('I.jsx("span",{children:fe?"Retenue":"Retenir"})',
         'I.jsx("span",{children:fe?"Retenue pour l’enquête":"Garder pour l’enquête"})')
    once('children:["Enquête",Q.length?\x60 · \x24{Q.length}\x60:""]',
         'children:["Créer une enquête",Q.length?\x60 · \x24{Q.length}\x60:""]')
    return s.encode()
