(function(){
  "use strict";
  var $=function(s,r){return (r||document).querySelector(s)};
  var $$=function(s,r){return Array.prototype.slice.call((r||document).querySelectorAll(s))};
  function esc(s){return String(s).replace(/[&<>"']/g,function(c){return {"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]})}

  // ---------- nav ----------
  var t=$(".nav-toggle"),nav=$("#nav");
  if(t&&nav){
    t.addEventListener("click",function(){var o=nav.classList.toggle("open");t.setAttribute("aria-expanded",String(o))});
    nav.addEventListener("click",function(e){if(e.target.tagName==="A"){nav.classList.remove("open");t.setAttribute("aria-expanded","false")}});
  }

  // ---------- lead-source tracking (first touch, this browser session) ----------
  var SKEY="saferadius.src.v1",src={};
  try{src=JSON.parse(sessionStorage.getItem(SKEY))||{}}catch(e){src={}}
  if(!src.landing_page){
    var q=new URLSearchParams(location.search);
    var ref="";try{ref=document.referrer&&new URL(document.referrer).host!==location.host?document.referrer:""}catch(e){}
    src={utm_source:q.get("utm_source")||"",utm_medium:q.get("utm_medium")||"",utm_campaign:q.get("utm_campaign")||"",utm_content:q.get("utm_content")||"",
      referrer:ref,landing_page:location.pathname+location.search};
    var host="";try{host=ref?new URL(ref).host.replace(/^www\./,""):""}catch(e){}
    if(!src.utm_source&&/(^|\.)facebook\.com$|(^|\.)fb\.com$|^l\.facebook\.com$|^m\.facebook\.com$/.test(host))src.utm_source="facebook";
    src.lead_source=src.utm_source||host||"direct";
    try{sessionStorage.setItem(SKEY,JSON.stringify(src))}catch(e){}
  }
  $$("form[data-netlify]").forEach(function(f){
    Object.keys(src).forEach(function(k){var i=f.querySelector('input[type=hidden][name="'+k+'"]');if(i)i.value=String(src[k]).slice(0,300)});
  });

  // ---------- weekly digest form (home + up to 2 daycare/school places) ----------
  var dg=$("#digest-signup");
  var dgPlaces=[];
  var LAPEER_ZIPS={"48003":1,"48412":1,"48421":1,"48428":1,"48444":1,"48446":1,"48455":1,"48461":1,"48464":1,"48727":1,"48760":1};
  var LAPEER_TOWNS={"almont":1,"attica":1,"columbiaville":1,"dryden":1,"imlay":1,"imlay city":1,"lapeer":1,"metamora":1,"north branch":1,"otter lake":1,"clifford":1,"silverwood":1};
  function normTown(s){return String(s||"").toLowerCase().replace(/\./g,"").replace(/[^a-z\s]/g," ").replace(/\s+/g," ").trim()}
  function isLapeerTown(s){var t=normTown(s);return !!(t&&LAPEER_TOWNS[t])}
  function isLapeerHome(zipOrTown){
    var z=extractZip({label:zipOrTown});
    if(z)return !!LAPEER_ZIPS[z];
    return isLapeerTown(zipOrTown);
  }
  function inLapeerBbox(lat,lng){return lat>=42.86&&lat<=43.36&&lng>=-83.55&&lng<=-82.95}
  function formatAddr(p){var cityzip=[p.city,p.zip].filter(Boolean).join(" ");return [p.addr,cityzip].filter(Boolean).join(", ")}
  function dgLabel(p){if(p.label)return p.label;var rest=formatAddr(p);return [p.name,rest].filter(Boolean).join(", ")}
  function extractZip(p){if(p.zip&&/^\d{5}$/.test(p.zip))return p.zip;var m=String(p.label||p.name||p.addrLine||"").match(/\b(\d{5})\b/);return m?m[1]:""}
  function syncDaycareFields(){
    var a=$("#daycare_1"),b=$("#daycare_2");
    if(a)a.value=dgPlaces[0]?dgPlaces[0].label:"";
    if(b)b.value=dgPlaces[1]?dgPlaces[1].label:"";
  }
  function renderDgPlaces(){
    var ul=$("#dgPlaceList");if(!ul)return;
    ul.innerHTML="";
    dgPlaces.forEach(function(p,i){
      var li=document.createElement("li");li.className="dg-place";
      li.innerHTML='<span><strong>'+esc(p.name||p.label)+'</strong>'+(p.addrLine?'<small>'+esc(p.addrLine)+'</small>':'')+'</span>'+
        '<button type="button" class="remove" aria-label="Remove '+esc(p.name||"place")+'" data-dg-rm="'+i+'">×</button>';
      ul.appendChild(li);
    });
    var add=$("#dgPlaceAdd"),full=$("#dgPlaceFull");
    if(add)add.hidden=dgPlaces.length>=2;
    if(full)full.hidden=dgPlaces.length<2;
    syncDaycareFields();
  }
  function addDigestPlace(p){
    var label=dgLabel(p);
    if(!label)return "empty";
    var zip=extractZip(p);
    if(!zip)return "needzip";
    if(!LAPEER_ZIPS[zip])return "outside";
    if(dgPlaces.some(function(x){return x.label.toLowerCase()===label.toLowerCase()}))return "already";
    if(dgPlaces.length>=2)return "full";
    var addrLine=p.addrLine||formatAddr(p);
    dgPlaces.push({name:p.name||label,addrLine:addrLine,label:label});
    renderDgPlaces();
    return "ok";
  }
  function setDgMsg(text){var msg=$("#dgMsg");if(msg)msg.textContent=text||""}
  function flushTypedPlace(){
    var inp=$("#dgDaycareInput");if(!inp)return "empty";
    var v=inp.value.trim();if(!v)return "empty";
    var res=addDigestPlace({name:v,label:v,addrLine:""});
    if(res==="ok")inp.value="";
    return res;
  }
  if(dg){
    var listEl=$("#dgPlaceList");
    if(listEl){listEl.addEventListener("click",function(e){
      var btn=e.target.closest("[data-dg-rm]");if(!btn)return;
      dgPlaces.splice(+btn.getAttribute("data-dg-rm"),1);renderDgPlaces();setDgMsg("");
    })}
    var addBtn=$("#dgAddPlace");
    if(addBtn){addBtn.addEventListener("click",function(){
      var res=flushTypedPlace();
      if(res==="empty"){$("#dgDaycareInput").focus();setDgMsg("Enter a name and address, or pick a place from the finder.");return}
      if(res==="needzip")setDgMsg("Include a Lapeer County ZIP, or pick a place from the finder.");
      else if(res==="outside")setDgMsg("The weekly digest currently covers Lapeer County places only. Pick a school or daycare from the finder, or include a Lapeer County ZIP.");
      else if(res==="already")setDgMsg("That place is already on your digest.");
      else if(res==="full")setDgMsg("You already have 2 places. Remove one to add another.");
      else setDgMsg("");
    })}
    var typed=$("#dgDaycareInput");
    if(typed){typed.addEventListener("keydown",function(e){if(e.key==="Enter"){e.preventDefault();if(addBtn)addBtn.click()}})}
    dg.addEventListener("submit",function(e){
      setDgMsg("");
      flushTypedPlace();
      var home=($("#dgPlace")||{}).value||"";
      if(!isLapeerHome(home)){
        e.preventDefault();
        setDgMsg("The weekly digest currently covers Lapeer County. Enter a Lapeer town or ZIP, or use Find my location.");
        var homeEl=$("#dgPlace");if(homeEl)homeEl.focus();
        return;
      }
      var picked=[];
      [["include_registry","Registry changes"],["include_crime","Crime digest"]].forEach(function(pair){
        var el=dg.querySelector('input[name="'+pair[0]+'"]');
        if(el&&el.checked)picked.push(pair[1]);
      });
      if(!picked.length){e.preventDefault();setDgMsg("Pick at least one topic for your weekly digest.");var first=dg.querySelector(".digest-topics input");if(first)first.focus();return}
      var list=dg.querySelector('input[name="topics_list"]');if(list)list.value=picked.join(", ");
      syncDaycareFields();
    });
    renderDgPlaces();

    // Find my location — only when clicked; one Nominatim request per click
    var locBtn=$("#dgFindLoc"),locMsg=$("#dgLocMsg"),locBusy=false;
    function setLocMsg(t){if(locMsg)locMsg.textContent=t||""}
    function setHomeCoords(lat,lng){
      var a=$("#home_lat"),b=$("#home_lng");
      if(a)a.value=lat==null?"":String(lat);
      if(b)b.value=lng==null?"":String(lng);
    }
    function reverseHome(lat,lng,cb){
      var url="https://nominatim.openstreetmap.org/reverse?format=jsonv2&lat="+encodeURIComponent(lat)+"&lon="+encodeURIComponent(lng)+"&addressdetails=1&zoom=18";
      fetch(url,{headers:{Accept:"application/json"},referrerPolicy:"origin"}).then(function(r){
        if(!r.ok)throw new Error("http");
        return r.json();
      }).then(function(d){
        var a=d.address||{};
        var street=[a.house_number,a.road].filter(Boolean).join(" ");
        var town=a.town||a.city||a.village||a.hamlet||a.municipality||"";
        var zip=String(a.postcode||"").replace(/\s+/g,"").slice(0,5);
        if(!/^\d{5}$/.test(zip))zip="";
        cb(true,{street:street,town:town,zip:zip,county:a.county||""});
      }).catch(function(){cb(false)});
    }
    if(locBtn){
      locBtn.addEventListener("click",function(){
        if(locBusy)return;
        if(!navigator.geolocation){setLocMsg("Location isn’t available in this browser. You can type your town or ZIP instead.");return}
        locBusy=true;locBtn.disabled=true;setLocMsg("Finding your location…");
        navigator.geolocation.getCurrentPosition(function(pos){
          var lat=pos.coords.latitude,lng=pos.coords.longitude;
          setHomeCoords(lat,lng);
          reverseHome(lat,lng,function(ok,data){
            locBusy=false;locBtn.disabled=false;
            var inCounty=false;
            if(ok&&data){
              inCounty=!!(data.zip&&LAPEER_ZIPS[data.zip])||isLapeerTown(data.town)||(data.county&&/lapeer/i.test(data.county));
            }
            if(!inCounty)inCounty=inLapeerBbox(lat,lng);
            if(!inCounty){
              setHomeCoords(null,null);
              setLocMsg("The weekly digest currently covers Lapeer County. That location looks like it’s outside the county. You can type a Lapeer town or ZIP instead.");
              return;
            }
            if(ok&&data){
              if(data.street){var st=$("#dgStreet");if(st)st.value=data.street}
              var place=$("#dgPlace");
              if(place)place.value=[data.town,data.zip].filter(Boolean).join(" ")||data.town||data.zip||place.value;
            }
            setLocMsg("Location found.");
          });
        },function(err){
          locBusy=false;locBtn.disabled=false;
          if(err&&err.code===1)setLocMsg("Location permission was declined. You can type your town or ZIP instead.");
          else setLocMsg("Couldn’t get your location. You can type your town or ZIP instead.");
        },{enableHighAccuracy:false,timeout:10000,maximumAge:0});
      });
    }
  }


  // ---------- checklist (localStorage only) ----------
  var KEY="saferadius.places.v1";
  var ICON={home:"🏠",school:"🏫",daycare:"🧸",relative:"👵",sitter:"🧑‍🍼",other:"📍"};
  var LABEL={home:"Home",school:"School",daycare:"Daycare",relative:"Relative’s home",sitter:"Sitter’s home",other:"Other place"};
  function load(){try{return JSON.parse(localStorage.getItem(KEY))||[]}catch(e){return[]}}
  function save(p){try{localStorage.setItem(KEY,JSON.stringify(p))}catch(e){}}
  var places=load();
  function radLabel(r){return {".25":"¼ mile",".5":"½ mile","1":"1 mile","2":"2 miles","5":"5 miles"}[r]||r+" mi"}
  function render(){
    var ol=$("#placeList");if(!ol)return;ol.innerHTML="";
    places.forEach(function(p,i){
      var li=document.createElement("li");li.className="place"+(p.done?" done":"");
      var full=p.street+", "+p.city+", MI "+p.zip;
      li.innerHTML='<div class="place-top"><div><div class="place-title">'+(ICON[p.type]||"📍")+" "+esc(p.name||LABEL[p.type]||"Place")+'</div>'+
        '<div class="place-addr">'+esc(full)+' · <strong>'+radLabel(p.rad)+'</strong> radius</div></div>'+
        '<button class="remove" type="button" aria-label="Remove '+esc(p.name||LABEL[p.type]||"place")+'" data-rm="'+i+'">×</button></div>'+
        '<div class="place-actions"><a class="mini primary" href="https://mspsor.com/Alerts/Register" target="_blank" rel="noopener">Register at MSP ↗</a>'+
        '<button class="mini" type="button" data-copy="'+i+'">Copy address</button>'+
        '<label class="done-check"><input type="checkbox" data-done="'+i+'"'+(p.done?" checked":"")+'> Registered</label></div>';
      ol.appendChild(li);
    });
    var d=places.filter(function(p){return p.done}).length;
    $("#progress").textContent=d+" of "+places.length+" done";
    $("#emptyState").style.display=places.length?"none":"block";
  }
  var pf=$("#placeForm");
  if(pf){
    pf.addEventListener("submit",function(e){
      e.preventDefault();
      var zip=$("#pZip").value.trim();
      if(!/^\d{5}$/.test(zip)){$("#pZip").focus();return}
      places.push({type:$("#pType").value,name:$("#pName").value.trim(),street:$("#pStreet").value.trim(),city:$("#pCity").value.trim(),zip:zip,
        rad:($('input[name=rad]:checked')||{}).value||"1",done:false});
      save(places);render();pf.reset();
      $('input[name=rad][value="1"]').checked=true;
    });
    $("#placeList").addEventListener("click",function(e){
      var el=e.target;
      if(el.dataset.rm!==undefined){places.splice(+el.dataset.rm,1);save(places);render()}
      if(el.dataset.copy!==undefined){var p=places[+el.dataset.copy];var txt=p.street+", "+p.city+", MI "+p.zip;
        (navigator.clipboard?navigator.clipboard.writeText(txt):Promise.reject()).then(function(){el.textContent="Copied ✓"},function(){el.textContent=txt});
        setTimeout(function(){el.textContent="Copy address"},2200)}
    });
    $("#placeList").addEventListener("change",function(e){var i=e.target.dataset.done;if(i!==undefined){places[+i].done=e.target.checked;save(places);render()}});
    $("#clearAll").addEventListener("click",function(){if(confirm("Remove all places from this device?")){places=[];save(places);render()}});
    render();
  }

  // ---------- finder ----------
  var ALL=(window.SR_SCHOOLS||[]).concat(window.SR_CHILDCARE||[]);
  var ZIPS=window.SR_ZIPS||{};
  var origin={lat:ZIPS["48446"]?ZIPS["48446"][0]:43.05,lon:ZIPS["48446"]?ZIPS["48446"][1]:-83.32,label:"Lapeer (48446)",zip:"48446"};
  var filter="all",showAll=false;
  function miles(a,b,c,d){var R=3958.8,r=Math.PI/180,x=Math.sin((c-a)*r/2),y=Math.sin((d-b)*r/2);return 2*R*Math.asin(Math.sqrt(x*x+Math.cos(a*r)*Math.cos(c*r)*y*y))}
  function renderRes(){
    var box=$("#results");if(!box)return;
    var max=+$("#fMax").value;
    var list=ALL.filter(function(p){return filter==="all"||p.type===filter}).map(function(p){return {p:p,d:miles(origin.lat,origin.lon,p.lat,p.lon)}})
      .filter(function(x){return x.d<=max}).sort(function(a,b){return a.d-b.d});
    box.innerHTML="";
    var shown=showAll?list:list.slice(0,6);
    shown.forEach(function(x){
      var p=x.p,cc=p.type==="childcare";
      var div=document.createElement("div");div.className="res";
      div.innerHTML='<div class="res-top"><span class="res-name">'+esc(p.name)+'</span><span class="dist">'+x.d.toFixed(1)+' mi</span></div>'+
        '<span class="tag'+(cc?" cc":"")+'">'+(cc?"Licensed child care center":"Public school")+'</span>'+
        '<span class="res-addr">'+esc(p.addr)+", "+esc(p.city)+" "+esc(p.zip)+'</span>'+
        '<button class="mini primary" type="button">+ Add to my digest</button>';
      div.querySelector("button").addEventListener("click",function(){
        var res=addDigestPlace({name:p.name,addr:p.addr,city:p.city,zip:p.zip});
        var form=$("#digest-signup");
        if(form)form.scrollIntoView({behavior:"smooth"});
        setTimeout(function(){
          if(res==="full")setDgMsg("You already have 2 places. Remove one to add another.");
          else if(res==="already")setDgMsg("That place is already on your digest.");
          else if(res==="outside"||res==="needzip")setDgMsg("The weekly digest currently covers Lapeer County places only.");
          else setDgMsg("");
        },400);
      });
      box.appendChild(div);
    });
    if(!list.length){box.innerHTML='<p class="empty">No schools or child care centers in our list within '+max+' miles. The finder covers Lapeer County.</p>'}
    if(list.length>6&&!showAll){var b=document.createElement("button");b.className="mini more";b.type="button";b.textContent="Show all "+list.length+" places";b.onclick=function(){showAll=true;renderRes()};box.appendChild(b)}
    $("#fStatus").textContent="Showing "+Math.min(shown.length,list.length)+" of "+list.length+" places within "+max+" miles of "+origin.label+". Distances are straight-line and approximate.";
  }
  function byZip(){
    var z=$("#fZip").value.trim();
    if(!/^\d{5}$/.test(z)){$("#fStatus").textContent="Enter a 5-digit ZIP.";return}
    var c=ZIPS[z];
    if(!c){$("#fStatus").textContent="ZIP "+z+" is outside the finder’s area (about 40 miles around Lapeer).";return}
    origin={lat:c[0],lon:c[1],label:"ZIP "+z,zip:z};showAll=false;renderRes();
  }
  if($("#fGo")){
    $("#fGo").addEventListener("click",byZip);
    $("#fZip").addEventListener("keydown",function(e){if(e.key==="Enter"){e.preventDefault();byZip()}});
    $("#fMax").addEventListener("change",function(){showAll=false;renderRes()});
    $("#fLoc").addEventListener("click",function(){
      if(!navigator.geolocation){$("#fStatus").textContent="Location isn’t available in this browser.";return}
      $("#fStatus").textContent="Finding your location (it stays on your device)…";
      navigator.geolocation.getCurrentPosition(function(pos){origin={lat:pos.coords.latitude,lon:pos.coords.longitude,label:"your location",zip:""};showAll=false;renderRes()},
        function(){$("#fStatus").textContent="Couldn’t get your location. Enter a ZIP instead."},{timeout:8000});
    });
    $$(".seg button").forEach(function(b){b.addEventListener("click",function(){
      $$(".seg button").forEach(function(x){x.classList.remove("on")});b.classList.add("on");filter=b.dataset.f;showAll=false;renderRes()})});
    renderRes();
  }

  // ---------- news (headline, source, date, link only) ----------
  var nl=$("#newsList");
  if(nl){(window.SR_NEWS||[]).forEach(function(n){
    var d=new Date(n.d+"T12:00:00");
    var a=document.createElement("a");a.className="news-item";a.href=n.u;a.target="_blank";a.rel="noopener";
    a.innerHTML='<span class="news-meta">'+esc(n.s)+" · "+d.toLocaleDateString("en-US",{month:"short",day:"numeric",year:"numeric"})+'</span><span class="news-title">'+esc(n.t)+'</span><span class="news-go">Read at '+esc(n.s)+' ↗</span>';
    nl.appendChild(a);
  })}
})();
