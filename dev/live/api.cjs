process.on("uncaughtException",e=>{console.log("ERR",String(e.stack).slice(-700));process.exit(1)});const fs=require('fs');const R=require('path').join(__dirname,'../../');
const h=fs.readFileSync(R+'index.html','utf8');
const url=h.match(/https:\/\/vbzv[a-z]+\.supabase\.co/)[0], key=(h.match(/sb_publishable[^'"]*/)||h.match(/eyJ[A-Za-z0-9_.-]*/))[0];
global.self=global;global.importScripts=()=>{};global.location={href:"https://x.test/supabase.js",toString(){return this.href}};const lib=require(R+'supabase.js');const cc=(lib.createClient||global.supabase.createClient);
const s=Date.now().toString(36);let bad=0;
const ok=(n,c,x)=>{if(!c)bad++;console.log(c?'ok  ':'FAIL',n,c?'':JSON.stringify(x))};
(async()=>{const U=[];
 try{
 for(const n of ['a','b','c']){const sb=cc(url,key,{auth:{persistSession:false},realtime:{transport:class{}}});
  const email=`fitkada-test-${n}-${s}@example.com`;
  const r=await sb.auth.signUp({email,password:'Tt9!'+s+n,options:{data:{username:'t'+n+s,display_name:'Test '+n}}});
  if(r.error||!r.data.session){console.log('signup',n,r.error);throw 1}
  const id=r.data.user.id;U.push({sb,id,u:'t'+n+s});
  const p=await sb.from('profiles').insert({id,username:'t'+n+s,display_name:'Test '+n});ok('signup+profile '+n,!p.error,p.error)}
 const [A,B,C]=U;const W=(x,o)=>Object.assign({id:'wk_'+x+s+Math.random().toString(36).slice(2,8),user_id:null,name:'Bench',type:'strength',sets:3,reps:8,weight_kg:60,hidden:false,logged_at:new Date().toISOString()},o);
 let r=await A.sb.from('workouts').insert([W('a',{user_id:A.id,set_list:[{r:8,w:60}]}),W('h',{user_id:A.id,hidden:true,set_list:null})]);ok('A logs workouts with sets',!r.error,r.error);
 await C.sb.from('workouts').insert(W('c',{user_id:C.id}));
 r=await B.sb.from('workouts').select('id').eq('user_id',A.id);ok('stranger sees no workouts',r.data?.length===0,r);
 r=await B.sb.from('workouts').insert(W('x',{user_id:A.id}));ok('cannot write as someone else',!!r.error);
 r=await B.sb.from('profiles').update({avatar:'a3000000'}).eq('id',B.id);ok('picture saved',!r.error,r.error);r=await B.sb.from('profiles').update({avatar:'<b>'}).eq('id',B.id);ok('bad picture code refused',!!r.error);
 r=await A.sb.from('profiles').update({avatar:'a1111111'}).eq('id',B.id).select();ok('cannot change someone else’s picture',r.error||r.data.length===0,r);
 r=await A.sb.rpc('search_profiles',{q:B.u});ok('search finds B with picture',r.data?.length===1&&r.data[0].avatar==='a3000000',r);
 r=await A.sb.from('friendships').insert({requester:A.id,addressee:B.id});ok('A requests B',!r.error,r.error);
 r=await A.sb.from('friendships').update({status:'accepted'}).eq('requester',A.id).select();ok('sender cannot self-accept',r.error||r.data.length===0,r);
 r=await B.sb.from('friendships').update({requester:C.id,status:'accepted'}).eq('addressee',B.id);ok('forged friendship refused',!!r.error,r);
 r=await B.sb.from('workouts').select('id').eq('user_id',C.id);ok('C still private from B',r.data?.length===0,r);
 r=await B.sb.from('friendships').update({status:'accepted'}).eq('addressee',B.id).select();ok('B accepts',!r.error&&r.data.length===1,r);
 r=await B.sb.from('workouts').select('*').eq('user_id',A.id);ok('friend sees 1 (hidden one stays hidden) + sets',r.data?.length===1&&r.data[0].set_list?.[0].w===60,r);
 await A.sb.from('profiles').update({share_log:false}).eq('id',A.id);
 r=await B.sb.from('workouts').select('id').eq('user_id',A.id);ok('share log off hides it',r.data?.length===0,r);
 const pid=crypto.randomUUID(),path=`${A.id}/${pid}.png`,png=Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==','base64');
 r=await A.sb.storage.from('photos').upload(path,png,{contentType:'image/png'});ok('photo upload',!r.error,r.error);
 r=await B.sb.storage.from('photos').createSignedUrl(path,60);ok('friend opens photo',!r.error,r.error);
 r=await C.sb.storage.from('photos').createSignedUrl(path,60);ok('stranger cannot open photo',!!r.error,r);
 r=await A.sb.from('posts').insert({id:pid,user_id:A.id,workout:{name:'Bench'},caption:'hi',photo_path:path,media:[],tagged:[B.id]});ok('A posts, tags B',!r.error,r.error);
 r=await B.sb.from('comments').insert({post_id:pid,user_id:B.id,body:'nice'}).select();ok('B comments',!r.error,r.error);const cid=r.data?.[0]?.id;
 r=await B.sb.from('likes').insert({post_id:pid,user_id:B.id,kind:'fire'});ok('B reacts',!r.error,r.error);
 r=await C.sb.from('posts').select('id');ok('stranger sees no posts',r.data?.length===0,r);
 r=await C.sb.from('comments').insert({post_id:pid,user_id:C.id,body:'x'});ok('stranger cannot comment',!!r.error);
 r=await A.sb.from('duels').insert({challenger:A.id,opponent:B.id,metric:'workouts',days:7}).select();ok('duel sent',!r.error,r.error);const d=r.data?.[0]?.id;
 r=await B.sb.from('duels').update({status:'active'}).eq('id',d);r=await B.sb.rpc('duel_scores',{d});ok('duel scores',r.data?.length===2,r);
 const cr=crypto.randomUUID();r=await A.sb.from('crews').insert({id:cr,name:'Crew',goal_per_week:3,created_by:A.id});ok('crew',!r.error,r.error);
 await A.sb.from('crew_members').insert({crew_id:cr,user_id:A.id,status:'joined'});r=await A.sb.from('crew_members').insert({crew_id:cr,user_id:B.id,status:'invited'});ok('crew invite',!r.error,r.error);
 r=await B.sb.from('crew_members').update({status:'joined'}).eq('crew_id',cr).eq('user_id',B.id);ok('crew join',!r.error,r.error);
 r=await B.sb.rpc('crew_progress',{c:cr,tz:'Pacific/Auckland',weeks:12});ok('crew progress',!r.error&&r.data.length>=1,r);
 r=await C.sb.from('crews').select('id');ok('stranger sees no crew',r.data?.length===0,r);
 r=await A.sb.from('nudges').insert({from_user:A.id,to_user:B.id,day:new Date().toISOString().slice(0,10)});ok('nudge',!r.error,r.error);
 for(const m of h.matchAll(/from\('(\w+)'\)\.select\('([^']*)'\)/g)){r=await B.sb.from(m[1]).select(m[2]).limit(5);ok('app query '+m[1]+' '+m[2].slice(0,30)+' rows '+(r.data||[]).length,!r.error,r.error)}
 // reminders: a made-up phone address, so Google answers "gone" and the row is removed
 const ec=require('crypto').createECDH('prime256v1');ec.generateKeys();const now=new Date(Date.now()-60000).toISOString().slice(11,16),all=Object.fromEntries([0,1,2,3,4,5,6].map(i=>[i,'Push']));
 const rem=(x,o)=>Object.assign({endpoint:'https://fcm.googleapis.com/fcm/send/fitkada-test-'+x+s,p256dh:ec.getPublicKey('base64url'),auth:require('crypto').randomBytes(16).toString('base64url'),tz:'UTC',at:now,days:all},o),up=(u,v)=>u.sb.from('reminders').upsert(v,{onConflict:'endpoint'});
 r=await up(B,rem('b'));ok('reminder saved',!r.error,r.error);r=await up(B,rem('b',{days:{...all,9:'x'}}));ok('reminder changed',!r.error,r.error);
 r=await up(A,rem('b'));ok('cannot take over a phone',r.error?.code==='42501',r);r=await up(A,rem('a'));ok('second reminder',!r.error,r.error);
 r=await A.sb.from('reminders').select('endpoint');ok('sees only own reminder',r.data?.length===1,r);
 r=await up(C,rem('c',{tz:'Mars/Base'}));ok('unknown time zone refused',!!r.error);r=await up(C,rem('c',{endpoint:'https://evil.test/x'}));ok('unknown push host refused',!!r.error);
 r=await A.sb.from('push_keys').select('private_key');ok('signing key unreadable',!!r.error);r=await A.sb.rpc('reminders_claim');ok('cannot claim reminders',!!r.error);
 const key1=await (await fetch(url+'/functions/v1/remind')).json();ok('app has the right push key',h.includes(key1.key),key1);
 r=await (await fetch(url+'/functions/v1/remind',{method:'POST'})).json();console.log('     sender says',JSON.stringify(r));
 r=await B.sb.from('reminders').select('endpoint,last_sent');ok('due phone was contacted, dead address removed',r.data?.length===0,r);
 r=await A.sb.from('reminders').select('last_sent');ok('trained today: not reminded',r.data?.length===1&&r.data[0].last_sent===null,r);
 r=await A.sb.from('reports').insert({reporter:A.id,target_user:B.id,post_id:null,comment_id:cid,reason:'spam',details:null});ok('report sends',!r.error,r.error);
 r=await B.sb.from('reports').select('id');ok('reports unreadable',!!r.error);
 r=await A.sb.from('blocks').insert({blocker:A.id,blocked:B.id});ok('block works',!r.error,r.error);
 r=await B.sb.from('posts').select('id');ok('blocked: posts gone',r.data?.length===0,r);
 r=await B.sb.from('friendships').insert({requester:B.id,addressee:A.id});ok('blocked: cannot request',!!r.error);
 r=await B.sb.rpc('search_profiles',{q:A.u});ok('blocked: not in search',r.data?.length===0,r);
 r=await A.sb.from('comments').select('id').eq('post_id',pid);ok('blocked: comment hidden',r.data?.length===0,r);
 r=await A.sb.from('duels').select('id');ok('blocked: duel gone',r.data?.length===0,r);
 r=await B.sb.from('blocks').select('*');ok('blocked person is not told',r.data?.length===0,r);
 r=await A.sb.from('blocks').delete().eq('blocker',A.id).eq('blocked',B.id);r=await B.sb.from('friendships').insert({requester:B.id,addressee:A.id});ok('unblock allows request',!r.error,r.error);
 r=await A.sb.from('workouts').delete().eq('user_id',A.id).eq('hidden',true);ok('delete workout',!r.error,r.error);
 r=await A.sb.storage.from('photos').remove([path]);ok('photo delete',!r.error&&r.data.length===1,r);
 }catch(e){console.log('stopped',e);bad++}
 for(const x of U){const r=await x.sb.rpc('delete_my_account');ok('delete account '+x.u,!r.error,r.error)}
 console.log('failures',bad);process.exit(0)})();
