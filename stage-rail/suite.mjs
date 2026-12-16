// Called inside a fresh, offline, isolated chrome QA window only.
export async function runChecks({ev,capture,sleep,requested,pointerClick}){
  const verify=(ok,text)=>{if(!ok) throw new Error("FAIL "+text); console.log("OK "+text);};
  const invoke=(fn)=>ev("("+fn.toString()+")()");
  const measure=async(name,shot=true)=>{
    await sleep(360);
    const v=JSON.parse(await invoke(()=>{
      const rect=el=>{
        if(!el)return [0,0,0,0];
        const d=el.getBoundingClientRect();return [d.x,d.y,d.width,d.height].map(Math.round);
      };
      const main=SidebarController.sidebarMain, holder=SidebarController.sidebarContainer;
      const r=id=>rect(document.getElementById(id));
      const tabs=document.getElementById('TabsToolbar');
      const actions=[...main.shadowRoot.querySelectorAll("moz-button[view]")].map(e=>[e.getAttribute("view"),...rect(e)]);
      const group=main.buttonGroup, list=document.getElementById("alltabs-button"), sidebar=document.getElementById("sidebar-button");
      const hit=el=>{
        if(!el)return false;
        const {x,y,width:w,height:h}=el.getBoundingClientRect();
        const point=el.getRootNode().elementFromPoint(x+w/2,y+h/2);
        return !!(w && h && point && el.contains(point));
      };
      const all=[...main.shadowRoot.querySelectorAll("moz-button[view]")];
      const visible=all.filter(el=>getComputedStyle(el).visibility!=="hidden");
      const more=document.getElementById("tools-overflow-list");
      return JSON.stringify({
        locale:Services.locale.appLocaleAsBCP47,
        size:[innerWidth,innerHeight],edge:document.documentElement.getAttribute("prague-dock"),
        panel:SidebarController.currentID,vertical:SidebarController.sidebarVerticalTabsEnabled,
        hidden:holder.hidden, parent:holder.parentNode.id,count:document.querySelectorAll("sidebar-main").length,
        tabs:rect(tabs), rail:rect(holder),strip:r('tabbrowser-tabs'), title:rect(tabs.querySelector('.titlebar-buttonbox-container')),
        list:r('alltabs-button'),panelBox:r('sidebar-box'),nav:r('nav-bar'),content:r('tabbrowser-tabbox'),
        bookmarks:r('PersonalToolbar'),import:r('import-button'), children:[...document.getElementById("PersonalToolbar").children].map(c=>c.id||c.localName),
        group:[group?.getAttribute("orientation"),group?.clientWidth,group?.scrollWidth],
        tools:actions, visible:visible.map(el=>el.getAttribute('view')),hits:visible.map(hit),
        more:[...more.children].map(x=>x.getAttribute("view")), arrow:rect(main.moreToolsButton), moreHit:hit(main.moreToolsButton),
        searchHit:hit(list),searchLabel:list.getAttribute("tooltiptext"), tabCount:gBrowser.tabs.length,
        toggle:[sidebar.checked,sidebar.dataset.l10nId],hasToolbar:SidebarController.pragueFixedRail,
        noDrag:[main, holder, list, main.moreToolsButton].map(e=>getComputedStyle(e).getPropertyValue("-moz-window-dragging")),
        drag:getComputedStyle(tabs.querySelector('.titlebar-spacer[type="pre-tabs"]')).getPropertyValue("-moz-window-dragging"),
        selected:SidebarController.browser.contentDocument?.querySelector('sidebar-customize')?.shadowRoot?.querySelector('input[name=prague-dock]:checked')?.value,
        etp:Services.prefs.getStringPref('browser.contentblocking.category'), upload:Services.prefs.getBoolPref('datareporting.healthreport.uploadEnabled'),
        https:Services.prefs.getBoolPref('dom.security.https_only_mode'), suggest:Services.prefs.getBoolPref('browser.search.suggest.enabled')
      });
    }));
    console.log(name,JSON.stringify(v));
    if(shot)await capture(name);
    verify(v.count===1 && v.content[2]>100 && v.content[3]>100,name+" one rail, visible content");
    return v;
  };
  const checkTop=(v,name)=>{
    const [x,y,w,h]=v.rail;
    verify(v.parent==="TabsToolbar" && v.edge==="top" && !v.vertical && !v.hidden,name+" single inline top");
    verify(y>=v.tabs[1]-1 && y+h<=v.tabs[1]+v.tabs[3]+1 && v.nav[1]>=y+h-1,name+" within tab row");
    verify(x>=v.strip[0]+v.strip[2]-1 && x+w<=v.size[0]+1 && (!v.title[2]||x+w<=v.title[0]+1),name+" no tab/window overlap");
    verify(v.group[0]==="horizontal" && v.tools.some(t=>t[0]==="viewGenaiChatSidebar")&&v.tools.length>=5 && v.tools.every(t=>t[3]>15&&t[4]>15),name+" horizontal native tools");
    verify(v.bookmarks[3]===0 && v.content[1]-v.nav[1]-v.nav[3]<18,name+" no extra bar");
    verify(v.searchHit && v.list[2]>=24 && v.list[0]+v.list[2]<=x+1,name+" native search separate and hittable");
    verify(v.hits.every(Boolean) && v.visible.length+v.more.length===v.tools.length && v.more.every(id=>!v.visible.includes(id)),name+" all tool centres reachable or in More");
    verify(v.more.length?v.moreHit:!v.arrow[2],name+" discoverable overflow");
    if(v.drag||v.noDrag.some(Boolean))verify(v.noDrag.every(x=>x==="no-drag") && v.drag==="drag",name+" no-drag and drag computed rules");
    else verify(v.strip[0]>=8 && v.rail[0]>v.strip[0],name+" spacer reserved; internal drag property audited in package CSS");
    if(v.size[0]>1000)verify(!v.more.length && v.group[2]<=v.group[1]+1,name+" wide tools complete");
  };
  const click=async id=>{
    const done=await ev("(()=>{const el=SidebarController.sidebarMain.shadowRoot.querySelector('[view="+id+"]'); if(!el)return false;el.click();return true})()");
    if(!done)throw Error("Missing action "+id);
    await sleep(320);
  };
  const toggle=()=>ev("document.getElementById('sidebar-button').click();true;");
  const search=async name=>{
    const center=await invoke(()=>{
      const el=document.getElementById("alltabs-button");
      const rect=el.getBoundingClientRect();
      const x=rect.x+rect.width/2,y=rect.y+rect.height/2;
      const point=document.elementFromPoint(x,y);
      if(!el.contains(point)) return false;
      return JSON.stringify([x,y]);
    });
    if(center)await pointerClick(JSON.parse(center));
    await sleep(350);
    const menu=await invoke(()=>document.getElementById("allTabsMenu-allTabsView")?.closest("panel")?.state);
    verify(center && menu==="open",name+" native tab list opens by centre mouse hit");
    await ev("document.getElementById('allTabsMenu-searchTabs').click();true;");
    await sleep(220);
    verify((await ev("gURLBar.searchMode?.entry"))==="tabmenu",name+" search mode entered");
    await ev("gTabsPanel.hideAllTabsPanel();gURLBar.handleRevert();gBrowser.selectedBrowser.focus();true;");
    await sleep(220);
  };
  const stable=async (expected, name,before)=>{
    const state=await measure(name,false);
    checkTop(state,name);
    verify(state.toggle[0]===!!expected && state.toggle[1]===(expected?"sidebar-widget-hide-sidebar2":"sidebar-widget-show-sidebar2"),name+" help and checked state");
    verify(state.panel===expected && JSON.stringify([before.list,before.rail])===JSON.stringify([state.list,state.rail]),name+" panel state and zero toolbar shift");
  };
  await ev("window.resizeTo(1288,955);true;");
  const defaults=JSON.parse(await invoke(()=>JSON.stringify({
    active:Services.prefs.getStringPref("sidebar.main.tools",""),
    chat:Services.prefs.getBoolPref("browser.ml.chat.enabled",false),
    providerSet:!!Services.prefs.getStringPref("browser.ml.chat.provider",""),
    selected:SidebarController.currentID,
    sideDocument:document.getElementById("sidebar").getAttribute("src"),
    choices:[...SidebarController.toolsAndExtensions].map(([key,val])=>[key,val.disabled,val.hidden])
  })));
  console.log("Sidebar defaults",defaults);
  verify(!defaults.providerSet && !defaults.selected && !defaults.sideDocument,"no provider selected or sidebar document loaded on startup");
  const v=await measure("top");
  checkTop(v,"initial");
  verify(v.locale===requested,"native locale");
  await toggle();await stable("viewBookmarksSidebar","drawer opened",v);
  await search("drawer open");
  await toggle();await stable("","drawer closed",v);
  await search("drawer closed");
  await ev("SidebarController._state.userLauncherVisible=false;true;");
  await stable("","restored hidden launcher",v);
  verify(v.etp==="strict"&&!v.upload&&!v.suggest&&v.https,"fresh profile protections");
  for(const id of ["viewBookmarksSidebar","viewHistorySidebar","viewCustomizeSidebar"]){
    if(!v.tools.some(t=>t[0]===id))throw Error("missing "+id);
    await click(id);
    const after=await measure(id,id==="viewHistorySidebar");
    verify(after.panel===id && after.panelBox[2]>0,id+" opens");
    checkTop(after,id);
    if(id==="viewHistorySidebar"){
      await toggle();await stable("","history closed",after);
      await toggle();await stable(id,"history remembered",after);
    }
  }
  for(const name of ["right","top","bottom","left","top"]){
    const clicked=await ev("(()=>{const btn=SidebarController.browser.contentDocument.querySelector('sidebar-customize')?.shadowRoot?.querySelector('#prague-dock-"+name+"');if(!btn)return false;btn.click();return true})()");
    if(!clicked)throw Error("Missing edge "+name);
    await sleep(260);
    const a=await measure("picker-"+name);
    verify(a.selected===name,"picker "+name);
    if(name==="top")checkTop(a,"return top");
    else if(name==="bottom") verify(a.parent==="browser" && a.edge==="bottom" && a.rail[1]>=a.content[1]+a.content[3]-1,"bottom bar");
    else verify(a.parent==="browser" && !a.edge && (name==="right"?a.rail[0]>a.content[0]:a.rail[0]<a.content[0]),"side "+name);
  }
  await ev("SidebarController.hide();true;");
  await sleep(400);
  await invoke(()=>{gBrowser.pinTab(gBrowser.tabs[0]);for(let i=0;i<16;i++)gBrowser.addTrustedTab("about:blank");return true;});
  for(const [width,density] of [[850,1],[850,2],[670,0],[640,0],[500,0],[500,2],[1400,0]]){
    await ev("window.resizeTo("+width+",700); Services.prefs.setIntPref('browser.uidensity',"+density+");true;");
    const d=await measure("dense-"+width+"-"+density);
    checkTop(d,"dense "+width+" "+density);
    verify(d.tabCount===17,"one pinned + 16 background tabs");
    if(width===500){
      await search("narrow "+density);
      const id=d.more.includes("viewResourceMonitorSidebar")?"viewResourceMonitorSidebar":"viewHistorySidebar";
      verify(d.more.includes(id),"narrow menu has a local tool");
      await ev("SidebarController.sidebarMain.moreToolsButton.click();true;");
      await sleep(280);
      verify((await ev("document.getElementById('sidebar-tools-overflow').state"))==="open","more menu opens");
      await ev("document.querySelector('#tools-overflow-list [view="+id+"]').click();true;");
      await sleep(370);
      verify((await ev("SidebarController.currentID"))===id,"real More action "+id);
      await ev("SidebarController.hide();true;");await sleep(280);
    }
  }
  const wide=await measure("wide again",false);
  await toggle();
  const open=await measure("many-open",false);
  await stable(open.panel,"many tabs drawer open",wide);
  await toggle();await stable("","many tabs drawer closed",wide);
  await search("many tabs");
  for(const edge of ["bottom","top"]){
    await ev('SidebarController.setPragueDock("'+edge+'");true;');await sleep(310);
    for(const attr of ["inDOMFullscreen","fullscreenNavToolboxHidden"]){
      await ev('document.documentElement.setAttribute("'+attr+'","true");true;');await sleep(300);
      const result=await invoke(()=>{
        const el=SidebarController.sidebarContainer, box=el.getBoundingClientRect();
        if(!box.width||!box.height||box.bottom<=0||getComputedStyle(el).visibility!=="visible")return true;
        return !el.contains(document.elementFromPoint(box.x+5,box.y+5));
      });
      verify(result,edge+" "+attr+" chrome rule");
      await ev('document.documentElement.removeAttribute("'+attr+'");true;'); await sleep(260);
    }
  }
  checkTop(await measure("toolbar recovered",false),"post-fullscreen rules");
  await ev('Services.prefs.setBoolPref("sidebar.verticalTabs",true);true;');
  const side=await measure("native-vertical");
  verify(side.parent==="browser"&&side.vertical&&!side.edge,"native vertical restored");
  await ev('SidebarController.setPragueDock("top");true;');
  await sleep(400);
  const extra=await invoke(async()=>{
    const {PlacesUtils}=ChromeUtils.importESModule("resource://gre/modules/PlacesUtils.sys.mjs");
    const bookmark=await PlacesUtils.bookmarks.insert({
      parentGuid:PlacesUtils.bookmarks.toolbarGuid, url:"https://example.org/#qa", title:"QA Bookmark"
    });
    return !!bookmark.guid;
  });
  await sleep(600);
  const withBookmark=await measure("bookmark",false);
  verify(extra && withBookmark.bookmarks[3]>0,"populated bookmarks remain visible");
  console.log("RAIL PASSED",requested);
}
