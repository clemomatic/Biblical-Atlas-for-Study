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
    new='{key:"maps",label:"Atlas",icon:"map",aria:"Ouvrir l’Atlas biblique",tone:"bible",run:()=>void this.host.openAtlas()},{key:"talk",label:"Discours",icon:"presentation",aria:"Ouvrir l’Atelier discours",tone:"collect",run:()=>{if(typeof this.host.openTalkStudio==="function")void this.host.openTalkStudio();else this.setTab("studio")}},{key:"collect",label:"Collecte",icon:"inbox",aria:"Trouvailles",tone:"collect",run:()=>this.setTab("collect")}])'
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
    # Lead with the task, not the application structure. Keep native state and callbacks.
    replace_once('this.renderStudySearch(h),e.insertBefore(h,a);',
                 'this.renderStudySearch(h),e.prepend(h);')
    replace_once('e.createEl("h2",{cls:"jwsd-ux-study-heading",text:"Mon étude"});const jwsdResume=e.createDiv({cls:"jwsd-ux-resume"});He(jwsdResume,"Reprendre la lecture","book-open",()=>this.setTab("refs"));He(jwsdResume,"Retrouver mes idées","lightbulb",()=>this.setTab("collect"));',
                 'const jwsdResume=e.createDiv({cls:"jwsd-ux-resume"});if(this.pinnedRef||this.noteTitle){const resume=He(jwsdResume,"Reprendre ma lecture","book-open",()=>this.setTab("refs"));resume.title=this.pinnedRef?.label||this.noteTitle}else He(jwsdResume,"Lire un passage","book-open",()=>{this.setTab("refs"),this.scroller.querySelector(".biblelab-quick-reference input")?.focus()});He(jwsdResume,"Explorer l’Atlas","map",()=>void this.host.openAtlas());')
    replace_once('h.createEl("h2",{text:"Que veux-tu approfondir ?"})',
                 'h.createEl("h2",{text:"Que veux-tu étudier ?"})')
    replace_once('placeholder:"Sujet, verset ou lien WOL…","aria-label":"Rechercher dans JW Study Desk"',
                 'placeholder:"Un sujet, un verset, une publication…","aria-label":"Rechercher dans JW Study Desk"')
    replace_once('Y.setIcon(n,"arrow-right"),a.addEventListener("submit",o=>{o.preventDefault(),this.launchStudy(i.value)})',
                 'Y.setIcon(n,"search"),n.title="Chercher ou lire une référence",a.addEventListener("submit",o=>{o.preventDefault(),this.launchStudy(i.value)})')
    # Search: keep the original provider and expose the existing reading/collection actions.
    replace_once('Gl(this.scroller,"Recherche WOL","Sur le site officiel, dans Obsidian."),this.searchField(this.scroller,this.query,"Sujet, publication ou verset…",W=>{this.query=W},()=>this.openSearch());',
                 'Gl(this.scroller,"Rechercher","Publications et références bibliques"),this.searchField(this.scroller,this.query,"Sujet, publication ou verset…",W=>{this.query=W},()=>this.openSearch()),this.scroller.append(e);')
    replace_once('this.searchScope=W.value,this.render(),this.query.trim()&&this.openSearch()',
                 'this.searchScope=W.value,this.render()')
    replace_once('He(d,"Conserver cette recherche","bookmark-plus"',
                 'He(d,"Garder la recherche","bookmark-plus"')
    replace_once('this.setTab("collect")}).addClass("biblelab-icon-only"),He(d,"Ouvrir WOL"',
                 'this.setTab("collect")}),He(d,"Ouvrir WOL"')
    replace_once('He(w,"Lire dans le panneau","book-open-text",()=>{const W=this.query.trim();if(!W){new Y.Notice("Saisis un verset, une référence ou un lien WOL.");return}this.focusReference(la(W)||this.referenceUrl(W),W)})',
                 'He(d,"Lire la référence","book-open-text",()=>{const W=this.query.trim();if(!W){new Y.Notice("Saisis un verset, une référence ou un lien WOL.");return}const url=la(W)||this.referenceUrl(W);if(!url){new Y.Notice("Cette référence n’a pas été reconnue. Essaie une recherche WOL.");return}this.focusReference(url,W)})')
    replace_once('h.createSpan({text:"Autres actions et conseils"})',
                 'h.createSpan({text:"Options de recherche"})')
    # Reader: keep the navigation and pinned passage; label the existing action as an explicit next step.
    replace_once(',He(w,"Dans mes notes","notebook-text",()=>this.searchNotesFromDesk(this.pinnedRef.label))',
                 ';const jwsdReadingActions=w.createDiv({cls:"jwsd-ux-reading-actions"});He(jwsdReadingActions,"Retrouver dans mes notes","notebook-text",()=>this.searchNotesFromDesk(this.pinnedRef.label));He(jwsdReadingActions,"Explorer l’Atlas","map",()=>void this.host.openAtlas())')
    replace_once('Gl(this.scroller,"Collecte et idées","Une découverte à garder, une phrase à construire.")',
                 'Gl(this.scroller,"Mes idées et références","Retrouve ce que tu as conservé pendant tes recherches.")')
    return s.encode()
