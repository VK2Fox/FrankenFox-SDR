const assert=require('node:assert/strict');
const fs=require('node:fs'),vm=require('node:vm'),path=require('node:path');
const {ReadableStream,WritableStream}=require('node:stream/web');
const html=fs.readFileSync(path.join(__dirname,'../tools/FrankenFox-HamHub.html'),'utf8');
const m={exports:{}};
vm.runInNewContext(html.match(/<script>([\s\S]*?)<\/script>/)[1],{module:m,TextEncoder,TextDecoder,setTimeout,clearTimeout});
const {extractReply,parseApps,parseSnapshot,parseImport,H2Session,EXPECTED}=m.exports;
const info="Board: PortaPack Application\r\nMayhem Version: "+EXPECTED+"\r\nDevice: HackRF One\r\nHackRF Board Rev: HackRF R1-R5\r\nFlash Runtime: 1MB\r\nFlash Current: 1MB";
const sys="M0 heap: 29808\r\nuptime: 34";
const radio="receiver_model.target_frequency: 915075000\r\nreceiver_model.sampling_rate: 6000000";
const apps="ff_mesh_survey Mesh Survey [RX]\r\nfoxhunt_rx Fox Hunt [RX]\r\nok";
assert.equal(extractReply("ch> ","info"),null);
assert.equal(extractReply("ch> info\r\n"+info+"\r\nch","info"),null);
assert.equal(extractReply("ch> \r\nch> info\r\n"+info+"\r\nch> ","info"),info.replaceAll("\r\n","\n"));
assert.equal(parseApps("ff_mesh_survey Mesh Survey [RX]"),null);
assert.equal(parseApps(apps).length,2);
const p=parseSnapshot(info,sys,radio,apps);
assert.equal(p.version,EXPECTED);assert.equal(p.rx,"915.075 MHz");assert.equal(p.sample,"6 MS/s");assert.equal(p.appList.length,2);
assert.throws(()=>parseSnapshot("Board: wrong\nMayhem Version: "+EXPECTED,"","",null));
const imported=parseImport("ch> info\r\n"+info+"\r\nch> sysinfo\r\n"+sys+"\r\nch> radioinfo\r\n"+radio+"\r\nch> applist\r\n"+apps+"\r\nch> ");
assert.equal(imported.appList.length,2);
assert.equal(parseImport(info+"\n"+sys).appList,null);
function fakePort(id={usbVendorId:0x1d50,usbProductId:0x6018}, silent=false){
 let controller;const writes=[];const replies={info,sysinfo:sys,radioinfo:radio,applist:apps};
 return {writes,getInfo:()=>id,async open(){this.readable=new ReadableStream({start(c){controller=c;}});this.writable=new WritableStream({write(bytes){const s=new TextDecoder().decode(bytes),cmd=s.replaceAll("\b","").trim();writes.push(cmd);if(silent)return;const reply="ch> \r\nch> "+cmd+"\r\n"+replies[cmd]+"\r\nch> ";for(let i=0;i<reply.length;i+=5)controller.enqueue(new TextEncoder().encode(reply.slice(i,i+5)));}});},async setSignals(){},async close(){this.closed=true;}};
}
(async()=>{
 const fake=fakePort(),s=new H2Session(fake);
 await s.open();
 await assert.rejects(s.query("sysinfo"),/not allowed/);
 await assert.rejects(s.query("reboot"),/not allowed/);
 await s.query("info");assert.equal(s.verified,true);
 assert.match(await s.query("sysinfo"),/M0 heap: 29808/);
 assert.match(await s.query("applist"),/ff_mesh_survey/);
 await s.close();assert.equal(fake.closed,true);assert.equal(fake.writes.join(","),"info,sysinfo,applist");
 const wrong=new H2Session(fakePort({usbVendorId:1,usbProductId:2}));await assert.rejects(wrong.open(),/Select the PortaPack/);
 const silent=fakePort(undefined,true),t=new H2Session(silent);await t.open();await assert.rejects(t.query("info",30),/No complete reply/);assert.equal(silent.closed,true);
 console.log("HamHub: split replies, stale prompts, app inventory, imports, ID restriction, command allowlist, timeout and cleanup passed.");
})().catch(e=>{console.error(e);process.exitCode=1;});
