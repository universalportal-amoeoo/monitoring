/* Monitoring provision client code. Static site: no secrets, no backend calls except same-site data/visitors.json. */
(function(){
  "use strict";
  var C=window.PORTAL_CONFIG||{};
  var BASE=C.base||"/monitoring";
  function q(s,r){return (r||document).querySelector(s)}
  function qa(s,r){return [].slice.call((r||document).querySelectorAll(s))}
  function mailto(to,subject,body){return "mailto:"+to+"?subject="+encodeURIComponent(subject)+"&body="+encodeURIComponent(body)}

  /* Documentation-only IPv4 ranges (RFC 5737). The parser also enforces these. */
  function inDocRange(ip){
    var m=String(ip||"").trim().match(/^(\d{1,3})\.(\d{1,3})\.(\d{1,3})\.(\d{1,3})$/);
    if(!m)return false;
    var a=+m[1],b=+m[2],c=+m[3],d=+m[4];
    if([a,b,c,d].some(function(n){return n>255}))return false;
    return (a===198&&b===51&&c===100)||(a===203&&b===0&&c===113);
  }

  var f=q("#mon-form");
  if(f){
    var out=q("#mon-out"),box=q("#mon-text"),go=q("#mon-mail"),warn=q("#mon-warn");
    function val(n){return (f.elements[n].value||"").replace(/\r?\n/g," ").trim()}
    function build(){
      var account=val("account").toUpperCase();
      var body=["MONITORING",
        "account: "+account,
        "tenant_name: "+val("tenant_name"),
        "monitoring_policy: "+val("monitoring_policy"),
        "snmp_trap_destination: "+val("snmp_trap_destination"),
        "snmp_community: {{ snmp_community }}",
        "syslog_group: "+val("syslog_group"),
        "syslog_destination: "+val("syslog_destination"),
        "syslog_severity: "+val("syslog_severity"),
        "health_score_threshold: "+val("health_score_threshold"),
        "fault_notification_email: "+val("fault_notification_email"),
        "",
        "(Send this from your registered email address. Do not include passwords, community strings or APIC credentials. The community is always the placeholder {{ snmp_community }}.)"
      ].join("\n");
      return {account:account,body:body,subject:"MONITORING "+account};
    }
    function hints(){
      var msgs=[];
      var id=val("account").toUpperCase();
      if(id && !/^UP-\d{4}$/.test(id)) msgs.push("Account ID must look like UP-0001.");
      ["snmp_trap_destination","syslog_destination"].forEach(function(n){
        var v=val(n); if(v && !inDocRange(v)) msgs.push(n.replace(/_/g," ")+" must be an address in 198.51.100.0/24 or 203.0.113.0/24 (documentation ranges only).");
      });
      if(warn){
        if(msgs.length){warn.hidden=false;warn.textContent=msgs.join(" ");}
        else {warn.hidden=true;warn.textContent="";}
      }
    }
    function refresh(){
      hints();
      var m=build();
      box.value=m.body;
      var to=C.monitoringTo||"calamaro+monitoring@mail.grokbot.com";
      go.setAttribute("href",mailto(to,m.subject,m.body));
    }
    f.addEventListener("input",refresh);
    f.addEventListener("submit",function(e){
      e.preventDefault();
      hints();
      if(!f.checkValidity()){f.reportValidity();return}
      var trap=val("snmp_trap_destination"),log=val("syslog_destination");
      if(!inDocRange(trap)||!inDocRange(log)){if(warn)warn.hidden=false;return}
      if(!/^UP-\d{4}$/.test(val("account").toUpperCase())){if(warn)warn.hidden=false;return}
      refresh();out.hidden=false;window.location.href=go.getAttribute("href");
    });
    refresh();
  }

  var b=qa(".uvc");
  if(b.length){
    fetch(BASE+"/data/visitors.json?"+Date.now()).then(function(r){if(!r.ok)throw 0;return r.json()}).then(function(d){
      var p=location.pathname.replace(/\/index\.html$/,"").replace(/\/+$/,"")||"/";
      var n=0;(d.pages||[]).forEach(function(x){var xp=String(x.path||"").replace(/\/+$/,"")||"/";if(xp===p)n+=(+x.count||0)});
      b.forEach(function(e){e.textContent=(d.pages&&d.pages.length)?n:"not collected"});
    }).catch(function(){b.forEach(function(e){e.textContent="not collected"})});
  }

  if(C.goatcounter){
    window.goatcounter={path:function(){return location.pathname.replace(/\/index\.html$/i,"").replace(/\/+$/,"")||"/"}};
    var g=document.createElement("script");g.async=true;g.src="//gc.zgo.at/count.js";
    g.setAttribute("data-goatcounter","https://"+C.goatcounter+".goatcounter.com/count");document.head.appendChild(g);
  }

  var m=q("#comments-mount");
  if(m){
    var G=C.giscus||{};
    if(G.repo&&G.repoId&&G.categoryId){
      var s=document.createElement("script");s.src="https://giscus.app/client.js";
      s.setAttribute("data-repo",G.repo);s.setAttribute("data-repo-id",G.repoId);
      s.setAttribute("data-category",G.category||"Announcements");s.setAttribute("data-category-id",G.categoryId);
      s.setAttribute("data-mapping","pathname");s.setAttribute("data-strict","1");s.setAttribute("data-reactions-enabled","1");
      s.setAttribute("data-input-position","top");s.setAttribute("data-theme","preferred_color_scheme");s.setAttribute("data-lang","en");
      s.setAttribute("data-loading","lazy");s.crossOrigin="anonymous";s.async=true;m.appendChild(s);
    }else{
      m.innerHTML='<p class="small">Comments are not configured yet (Giscus repo not set in <code>config.js</code>). Not collected.</p>';
    }
  }
})();
