(function(){
  var ME='00000000-0000-0000-0000-00000000000a', BOB='00000000-0000-0000-0000-00000000000b';
  var now=new Date(), iso=function(d){var x=new Date(now);x.setDate(x.getDate()-d);return x.toISOString();};
  var F={
    profiles:[{id:ME,username:'peter',display_name:'Peter',share_log:true},{id:BOB,username:'bob',display_name:'Bob Smith',share_log:true}],
    friendships:[{id:1,requester:ME,addressee:BOB,status:'accepted',req:{id:ME,username:'peter',display_name:'Peter'},add:{id:BOB,username:'bob',display_name:'Bob Smith'}}],
    posts:[{id:'p1',user_id:BOB,workout:{name:'Deadlift',type:'strength',sets:3,reps:5,weightKg:140,isPB:true},caption:'New PB!',photo_path:null,media:[{path:'b/1.jpg',type:'image'},{path:'b/2.jpg',type:'image'}],tagged:[ME],created_at:iso(0),profiles:{username:'bob',display_name:'Bob Smith'},likes:[{user_id:BOB,kind:'fire'},{user_id:ME,kind:'muscle'}],comments:[{count:2}]}],
    crews:[{id:'c1',name:'Gym boys',goal_per_week:3,created_by:ME,created_at:iso(1),crew_members:[{user_id:ME,joined_at:iso(1),status:'joined',profiles:{username:'peter',display_name:'Peter'}},{user_id:BOB,joined_at:iso(1),status:'joined',profiles:{username:'bob',display_name:'Bob Smith'}}]},{id:'c2',name:'Morning runners',goal_per_week:2,created_by:BOB,created_at:iso(2),crew_members:[{user_id:BOB,joined_at:iso(2),status:'joined',profiles:{username:'bob',display_name:'Bob Smith'}},{user_id:ME,joined_at:iso(0),status:'invited',profiles:{username:'peter',display_name:'Peter'}}]}],
    duels:[{id:'d1',challenger:BOB,opponent:ME,metric:'workouts',days:7,status:'active',starts_at:iso(3),ends_at:new Date(Date.now()+4*864e5).toISOString(),a:{username:'bob',display_name:'Bob Smith'},b:{username:'peter',display_name:'Peter'}},
           {id:'d2',challenger:BOB,opponent:ME,metric:'volume',days:3,status:'pending',a:{username:'bob',display_name:'Bob Smith'},b:{username:'peter',display_name:'Peter'}}],
    nudges:[{id:5,from_user:BOB,to_user:ME,day:now.toISOString().slice(0,10),answered_at:null,f:{display_name:'Bob Smith'},t:{display_name:'Peter'}}],
    workouts:[{id:'wb1',user_id:BOB,name:'Deadlift',type:'strength',sets:3,reps:5,weight_kg:140,is_pb:true,hidden:false,logged_at:iso(0),updated_at:iso(0)},{id:'wb2',user_id:BOB,name:'Deadlift',type:'strength',sets:3,reps:5,weight_kg:130,is_pb:false,hidden:false,logged_at:iso(3),updated_at:iso(3)}],
    routines:[{id:'rb1',user_id:BOB,name:'Pull day',days:[1,4],exercises:[{name:'Deadlift',type:'strength',sets:3,reps:5}],updated_at:iso(5)}],
    comments:[], likes:[], deleted_items:[{kind:'workout',id:'gone-0001'}]
  };
  function wk(d){var x=new Date(d);x.setHours(0,0,0,0);x.setDate(x.getDate()-((x.getDay()+6)%7));return x.getFullYear()+'-'+String(x.getMonth()+1).padStart(2,'0')+'-'+String(x.getDate()).padStart(2,'0');}
  var RPC={search_profiles:[{id:'00000000-0000-0000-0000-00000000000c',username:'carol',display_name:'Carol'}],crew_progress:[{user_id:ME,week_start:wk(now),days:3},{user_id:BOB,week_start:wk(now),days:1},{user_id:ME,week_start:wk(new Date(Date.now()-7*864e5)),days:3},{user_id:BOB,week_start:wk(new Date(Date.now()-7*864e5)),days:4}],duel_scores:[{user_id:ME,score:3},{user_id:BOB,score:2}]};
  window.__calls=[];
  function B(t){var q={t:t,op:'select',f:[]},b={};
    ['select','order','limit','in','is','gte','ilike','or','neq','range'].forEach(function(m){b[m]=function(){return b;};});
    b.eq=function(k,v){q.f.push([k,v]);return b;};
    ['insert','update','delete','upsert'].forEach(function(m){b[m]=function(x){q.op=m;window.__calls.push([t,m,x]);return b;};});
    b.maybeSingle=function(){q.single=true;return b;};
    b.then=function(ok,bad){var d=q.op==='select'?(F[t]||[]).filter(function(r){return q.f.every(function(f){return r[f[0]]===undefined||r[f[0]]===f[1];});}):null;
      if(q.single)d=d&&d[0]||null; return Promise.resolve({data:d,error:null}).then(ok,bad);};
    return b;}
  window.supabase={createClient:function(){return{
    from:B, rpc:function(n){return Promise.resolve({data:RPC[n]||null,error:null});},
    auth:{getSession:function(){return Promise.resolve({data:{session:{user:{id:ME,user_metadata:{}}}}});},onAuthStateChange:function(){},signOut:function(){return Promise.resolve({});}},
    storage:{from:function(){return{createSignedUrls:function(p){return Promise.resolve({data:p.map(function(x){return{path:x,signedUrl:'data:image/svg+xml;utf8,'+encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" width="400" height="300"><rect width="400" height="300" fill="#345"/><text x="20" y="160" fill="#fff" font-size="30">'+x+'</text></svg>')};})});},upload:function(){return Promise.resolve({error:null});},remove:function(){},list:function(){return Promise.resolve({data:[]});}};}}
  };}};
})();
