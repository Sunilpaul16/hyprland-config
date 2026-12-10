const fs = require('fs');
const assert = require('assert');
const path = require('path');
const base = process.env.SHELL_CONFIG || path.join(__dirname, '..', 'quickshell', 'caelestia');
const titleSource = fs.readFileSync(path.join(base,'custom/AppLabel.js'),'utf8');
const hyprSource = fs.readFileSync(path.join(base,'custom/Scratchpads.qml'),'utf8');
const title = new Function(titleSource+'\nreturn title;')();
const lookup = {heuristicLookup: c => c === 'google-chrome' ? {name:'Google Chrome'} : null};
const tr = {trCtx: text => text};
function populated(values) {
    if (hyprSource.includes('readonly property var populatedSpecialWorkspaces:')) {
        const expression = hyprSource.split('readonly property var populatedSpecialWorkspaces:')[1].split('\n\n')[0].trim();
        return new Function('workspaces','backend','return '+expression)({values}, {isSpecialWorkspace: w => w?.lastIpcObject.type === 'special'});
    }
    return values.filter(w=>w.name.startsWith('special:') && w.lastIpcObject.windows>0);
}
function state(values, special, app='kitty') {
    return {get activeSpecialName(){return this.focusedMonitor.lastIpcObject.specialWorkspace.name;}, get focusedSpecialWorkspaceName(){return this.activeSpecialName;}, workspaces:{values},populatedSpecialWorkspaces:populated(values), scratchpadHistory:['special:magic','special:special'], get scratchpadNames(){return [...new Set([...this.scratchpadHistory,...this.populatedSpecialWorkspaces.map(w=>w.name)])];}, focusedMonitor:{lastIpcObject:{specialWorkspace:{name:special,address:special ? 'addr-'+special : ''}}}, activeToplevel:app?{lastIpcObject:{class:app,title:'Long private window title'}}:null};
}
let checks=0;
function eq(a,b){assert.strictEqual(a,b);checks++;}
eq(title(state([],''),lookup,tr),'kitty');
eq(title(state([],'','google-chrome'),lookup,tr),'Google Chrome');
eq(title(state([],'',null),lookup,tr),'Desktop');
const w=(name,windows=1)=>({name,address:'addr-'+name,lastIpcObject:{windows,type:name.startsWith('special:')?'special':'normal'}});
const values=[w('special:music'),w('special:magic'),w('special:communication'),w('special:special'),w('special:empty',0),w('2')];
eq(title(state([w('special:magic')],'special:magic'),lookup,tr),'Scratchpad 1 · kitty');
eq(title(state(values,'special:magic'),lookup,tr),'Scratchpad 1 · kitty');
eq(title(state(values,'special:special'),lookup,tr),'Scratchpad 2 · kitty');
const body=hyprSource.split('function cycleSpecialWorkspace(direction: string): void {')[1].split('\n}')[0].replace(/\}\s*$/, '');
const cycle = new Function('workspaces','focusedMonitor','lastSpecialWorkspace','focusWorkspace','root','direction',body);
function step(hypr, direction, last = '') {
    let focused=hypr.focusedMonitor.lastIpcObject.specialWorkspace.name;
    hypr.runSpecialAction=(ws, animation, toggle)=>{focused=ws; hypr.lastAnimation=animation; hypr.lastToggle=toggle;};
    cycle(hypr.workspaces,hypr.focusedMonitor,last,ws=>focused=ws,hypr,direction);
    hypr.focusedMonitor.lastIpcObject.specialWorkspace.name=focused;
    hypr.focusedMonitor.lastIpcObject.specialWorkspace.address=focused ? 'addr-'+focused : '';
    return focused;
}
const hypr=state(values,'special:magic');
eq(step(hypr,'next'),'special:special');
eq(step(hypr,'previous'),'special:magic');
eq(step(hypr,'previous'),'special:magic');
// Empty slots work even with no windows anywhere; moving past the end creates one.
const empty=state([],'');
eq(step(empty,'next'),'special:magic');
eq(step(empty,'next'),'special:special');
eq(title(empty,lookup,tr),'Scratchpad 2 · kitty');
eq(step(empty,'next'),'special:scratchpad3');
eq(step(empty,'next'),'special:scratchpad4');
eq(step(empty,'previous'),'special:scratchpad3');
eq(title(empty,lookup,tr),'Scratchpad 3 · kitty');
// Closing and reopening preserves the last empty scratchpad.
empty.focusedMonitor.lastIpcObject.specialWorkspace.name='';
eq(step(empty,'next','special:scratchpad3'),'special:scratchpad3');
// Existing named scratchpads remain reachable and keep their order after emptying.
const named=state([w('special:music')],'special:special');
eq(step(named,'next'),'special:music');
named.populatedSpecialWorkspaces=[];
eq(step(named,'next'),'special:scratchpad4');
eq(step(named,'previous'),'special:music');
// A scratchpad opened outside the cycling control is included as well.
const external=state([],'special:external');
eq(step(external,'next'),'special:scratchpad4');
eq(step(external,'previous'),'special:external');
eq(empty.lastAnimation,'');
eq(named.lastAnimation,'previous');
const openBody=hyprSource.split('function openLastSpecialWorkspace(): void {')[1].split('    function toggleLastSpecialWorkspace')[0].replace(/\}\s*$/, '');
const toggleBody=hyprSource.split('function toggleLastSpecialWorkspace(): void {')[1].split('    Timer {')[0].replace(/\}\s*$/, '');
let action;
const controller={activeSpecialName:'',runSpecialAction:(...args)=>action=args};
const hidden={lastIpcObject:{specialWorkspace:{name:''}}};
new Function('focusedMonitor','lastSpecialWorkspace','root',openBody)(hidden,'special:special',controller);
eq(action[0],'special:special'); eq(action[2],false);
new Function('focusedMonitor','lastSpecialWorkspace','root',toggleBody)(hidden,'special:special',controller);
eq(action[0],'special:special'); eq(action[2],true);
controller.activeSpecialName='special:scratchpad3';
new Function('focusedMonitor','lastSpecialWorkspace','root',toggleBody)({lastIpcObject:{specialWorkspace:{name:'special:scratchpad3'}}},'special:special',controller);
eq(action[0],'special:scratchpad3');
// An empty scratchpad must not inherit the underlying or previously focused app.
const activeBody=hyprSource.split('readonly property HyprlandToplevel activeToplevel: {')[1].split('\n    property string lastSpecialWorkspace:')[0].replace(/\}\s*$/, '');
const active=new Function('Hyprland','root',activeBody);
const top=name=>({workspace:{name,address:'addr-'+name}});
const focused=special=>({activeSpecialAddress:special ? 'addr-'+special : ''});
const regular=top('1');
const scratchpad=top('special:magic');
const normalState={activeToplevel:regular,focusedWorkspace:{toplevels:{values:[regular]}}};
eq(active(normalState,focused('special:special')),null);
eq(active({...normalState,activeToplevel:scratchpad},focused('special:special')),null);
eq(active({...normalState,activeToplevel:null},focused('special:special')),null);
eq(active({...normalState,activeToplevel:scratchpad},focused('special:magic')),scratchpad);
eq(active(normalState,focused('')),regular);
eq(active({...normalState,focusedWorkspace:{toplevels:{values:[]}}},focused('')),null);
eq(title(state([],'special:special',null),lookup,tr),'Scratchpad 2 · Desktop');
const nameExpression=hyprSource.split('readonly property string activeSpecialName:')[1].split('\n\n')[0].trim();
const specialName=new Function('backend','activeSpecialAddress','focusedMonitor','return '+nameExpression);
eq(specialName({focusedSpecialWorkspace:{name:'special:music'}},'ws-42',{}),'special:music');
eq(specialName({focusedSpecialWorkspace:null},'special:empty',{lastIpcObject:{specialWorkspace:{address:'special:empty'}}}),'special:empty');
eq(specialName({focusedSpecialWorkspace:null},'',{lastIpcObject:{specialWorkspace:{}}}),'');
eq(populated([{name:'special:ordinary',lastIpcObject:{type:'normal',windows:1}}]).length,0);
eq(populated([{name:'music',lastIpcObject:{type:'special',windows:1}}]).length,1);
eq(active({...normalState,activeToplevel:{workspace:{name:'special:magic',address:'other'}}},focused('special:magic')),null);
const serviceSource=fs.readFileSync(path.join(base,'services/Hypr.qml'),'utf8');
const luaBody=serviceSource.split('function luaString(value: string): string {')[1].split('    function focusWorkspace')[0].replace(/\}\s*$/, '');
const luaString=new Function('value',luaBody);
const runBody=hyprSource.split('function runSpecialAction(name: string, direction: string, toggle: bool): void {')[1].split('    function openLastSpecialWorkspace')[0].replace(/\}\s*$/, '');
let command;
let restarted=0;
const run=new Function('lastSpecialWorkspace','restoreSpecialAnimation','backend','Quickshell','name','direction','toggle',runBody);
const backend={luaString,trimWsName:name=>name.replace(/^special:/,'')};
const timer={stop:()=>{},restart:()=>restarted++};
const shell={execDetached:args=>command=args};
const special='special:quote"\\line\n7';
run('',timer,backend,shell,special,'next',false);
eq(command[0],'hyprctl');
eq(command[1],'eval');
eq(restarted,1);
const lua=require('child_process').execFileSync;
const prelude='hl={animation=function()end,dsp={focus=function(o)return o.workspace end,workspace={toggle_special=function(n)return n end}},dispatch=function(s)io.write(s)end}\n';
eq(lua('lua',['-e',prelude+command[2]],{encoding:'utf8',timeout:5000}),special);
run('',timer,backend,shell,special,'',true);
eq(restarted,1);
eq(lua('lua',['-e',prelude+command[2]],{encoding:'utf8',timeout:5000}),special.slice('special:'.length));
console.log(checks+' app-name, scratchpad label and cycling checks passed');
