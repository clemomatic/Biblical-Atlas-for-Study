"""Guarded edits to the exact 0.22.10 recovered bundle, not a reconstruction of TypeScript."""
def patch_study(bundle: bytes) -> bytes:
    s=bundle.decode()
    def replace_once(old,new):
        nonlocal s
        count=s.count(old)
        if count!=1:
            raise ValueError(f'Study UX anchor count {count}: {old[:120]}')
        s=s.replace(old,new,1)
    # Native sidebar tabs: use their original renderer and event handlers.
    old='{key:"collect",label:"Collecte",icon:"inbox",aria:"Trouvailles",tone:"collect",run:()=>this.setTab("collect")}])'
    new='{key:"maps",label:"Atlas",icon:"map",aria:"Ouvrir l’Atlas biblique",tone:"bible",run:()=>void this.host.openAtlas()},{key:"talk",label:"Discours",icon:"presentation",aria:"Ouvrir l’Atelier discours",tone:"collect",run:()=>void this.host.openTalkStudio()},{key:"collect",label:"Collecte",icon:"inbox",aria:"Trouvailles",tone:"collect",run:()=>this.setTab("collect")}])'
    # The sidebar host is the plugin; verify the method is present in recovered code.
    assert 'openTalkStudio' in s and 'this.host.openAtlas()' in s
    replace_once(old,new)
    # One main navigation, with a direct route back to the central dashboard.
    replace_once('He(i,"Lecture en cours","panel-right",()=>this.setTab("refs"))',
                 'He(i,"Accueil","house",()=>void this.host.openStudyDesk("home")),He(i,"Reprendre la lecture","panel-right",()=>this.setTab("refs"))')
    # Preserve the existing query input, active plan, idea list, and their handlers.
    replace_once('renderHome(){const e=this.scroller.createDiv({cls:"biblelab-focus-workspace"}),a=e.createDiv({cls:"biblelab-focus-context"})',
                 'renderHome(){const e=this.scroller.createDiv({cls:"biblelab-focus-workspace"});e.createEl("h2",{cls:"jwsd-ux-study-heading",text:"Mon étude"});const jwsdResume=e.createDiv({cls:"jwsd-ux-resume"});He(jwsdResume,"Reprendre la lecture","book-open",()=>this.setTab("refs"));He(jwsdResume,"Retrouver mes idées","lightbulb",()=>this.setTab("collect"));const a=e.createDiv({cls:"biblelab-focus-context"})')
    replace_once('this.renderStudySearch(h);const y=e.createDiv({cls:"biblelab-focus-section-title"})',
                 'this.renderStudySearch(h),e.insertBefore(h,a);const y=e.createDiv({cls:"biblelab-focus-section-title"})')
    return s.encode()
