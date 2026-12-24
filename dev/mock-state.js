// Stateful fake backend for dev/t/t26.py: keeps rows between reloads and refuses rows owned by someone else.
(function(){
 // stateful fake backend kept in sessionStorage-free localStorage key __db
 var K='__db',db;try{db=JSON.parse(localStorage.getItem(K))}catch(e){}
 var A='00000000-0000-0000-0000-00000000000a',B_='00000000-0000-0000-0000-00000000000b';
 db=db||Object.assign({session:null,profiles:[{id:A,username:'anna',display_name:'Anna',share_log:true},{id:B_,username:'ben',display_name:'Ben',share_log:true}],workouts:[],routines:[],posts:[],friendships:[],crews:[],duels:[],nudges:[],comments:[],likes:[],deleted_items:[],blocks:[],users:{'a@x':A,'b@x':B_}},window.__seed||{});
 function sv(){localStorage.setItem(K,JSON.stringify(db))} sv();
 window.__db=db;window.__emit=function(e){emit(e)};window.__fail=JSON.parse(sessionStorage.__fail||'{}');window.__calls=[];window.__fail=window.__fail||{};window.__delay=window.__delay||0;
 var cbs=[];function sess(){return db.session?{user:{id:db.session,user_metadata:db.meta||{}}}:null}
 var wait=function(){return new Promise(function(r){setTimeout(r,window.__delay)})};
 function Q(t){var q={t:t,op:'select',f:[]},b={};
  ['select','order','limit','gte','ilike','or','range','is'].forEach(function(m){b[m]=function(){return b}});
  b.eq=function(k,v){q.f.push(function(r){return r[k]===v});return b};b.neq=function(k,v){return b};b.in=function(k,v){q.f.push(function(r){return v.indexOf(r[k])>=0});return b};
  ['insert','update','delete','upsert'].forEach(function(m){b[m]=function(x){q.op=m;q.x=x;return b}});
  b.maybeSingle=function(){q.s=1;return b};
  b.then=function(ok,bad){return wait().then(function(){
   window.__calls.push([t,q.op,q.x]);
   var fl=window.__fail[t]||window.__fail['*'];if(fl)return{data:null,error:{message:fl===1?'TypeError: Failed to fetch':fl}};
   if(q.sel_)return;var T=db[t]=db[t]||[],hit=function(r){return q.f.every(function(f){return f(r)})};
   if(q.op==='select'){var d=T.filter(hit);d=JSON.parse(JSON.stringify(d));return{data:q.s?(d[0]||null):d,error:null}}
   if(q.op==='delete'){db[t]=T.filter(function(r){var h=hit(r);if(h&&(t==='workouts'||t==='routines'))db.deleted_items.push({kind:t.slice(0,-1),id:r.id,user_id:r.user_id});return!h});sv();return{data:null,error:null}}
   if(q.op==='update'){T.filter(hit).forEach(function(r){Object.assign(r,q.x)});sv();return{data:null,error:null}}
   var xs=[].concat(q.x),err=null;
   xs.forEach(function(x){if(t==='profiles'&&T.some(function(r){return r.username===x.username}))err={message:'duplicate key value violates unique constraint'};
     var o=T.filter(function(r){return r.id&&r.id===x.id})[0];if(o&&o.user_id&&o.user_id!==db.session)err={message:'new row violates row-level security policy (USING expression) for table "'+t+'"'}});
   if(err)return{data:null,error:err};
   xs.forEach(function(x){x=JSON.parse(JSON.stringify(x));var i=T.findIndex(function(r){return r.id&&r.id===x.id});if(i>=0)Object.assign(T[i],x);else T.push(x)});sv();return{data:null,error:null};
  }).then(ok,bad)};return b}
 function emit(e){cbs.forEach(function(c){c(e,sess())})}
 window.supabase={createClient:function(){return{from:Q,rpc:function(n){return wait().then(function(){return{data:[],error:null}})},
  auth:{getSession:function(){return wait().then(function(){return{data:{session:sess()}}})},onAuthStateChange:function(c){cbs.push(c)},
   signInWithPassword:function(o){return wait().then(function(){if(!db.users[o.email])return{error:{message:'Invalid login credentials'}};db.session=db.users[o.email];sv();emit('SIGNED_IN');return{data:{session:sess()},error:null}})},
   signUp:function(o){return wait().then(function(){var id='00000000-0000-0000-0000-0000000000'+(10+Object.keys(db.users).length);db.users[o.email]=id;db.session=id;db.meta=o.options.data;sv();emit('SIGNED_IN');return{data:{session:sess()},error:null}})},
   resetPasswordForEmail:function(e,o){window.__reset=[e,o];return Promise.resolve({error:null})},updateUser:function(o){window.__pw=o.password;return Promise.resolve({error:null})},
   signOut:function(o){window.__out=o;if(window.__offline)return Promise.resolve({error:{message:'Failed to fetch'}});return wait().then(function(){db.session=null;sv();emit('SIGNED_OUT');return{error:null}})}},
  storage:{from:function(){return{createSignedUrls:function(p){return Promise.resolve({data:p.map(function(x){return{path:x,signedUrl:'data:,'}})})},upload:function(){return Promise.resolve({error:null})},remove:function(){return Promise.resolve({})},list:function(){return Promise.resolve({data:[]})}}}}}}};
})();
