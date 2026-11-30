/* German display helpers. Stored values (adventure names, categories, tags) stay English
   so the shortlist, admin and leads work the same in every language. */
(function(){
  var D = window.EM_DE || {};
  function k(s){ return String(s==null?'':s).replace(/&amp;/g,'&').trim(); }
  window.emDeName = function(n){ var v=(D.names||{})[k(n)]; return v || n; };
  window.emDeCat  = function(c){ return (D.cats||{})[c] || c; };
  window.emDeUnit = function(u){ return (D.units||{})[k(u).toLowerCase()] || u; };
  window.emDeFact = function(f){ return (D.factLabels||{})[f] || f; };
  window.emDeTag  = function(t){ return (D.tags||{})[t] || t; };
  window.emDeDate = function(d){ return String(d||'').replace(/[A-Z][a-z]+/g, function(m){ return (D.months||{})[m] || m; }); };
  window.emDeRead = function(r){ return String(r||'').replace(/(\d+)\s*min read/i, '$1 Min. Lesezeit'); };
  window.emDeAdv = function(a){
    var d = (window.EM_DE_ACTS||{})[a.id];
    a.en = a.name;
    a.name = emDeName(a.name);
    if (d) { a.short = d.short || a.short; a.tag = d.tag || a.tag; if (d.desc) a.desc = d.desc; if (d.facts) a.facts = d.facts; }
    return a;
  };
  window.emDeNote = function(n){
    var d = (window.EM_DE_NOTES||{})[n.slug];
    var o = {}; for (var p in n) o[p] = n[p];
    o.date = emDeDate(n.date); o.readTime = emDeRead(n.readTime);
    if (d) { o.title = d.title || o.title; o.excerpt = d.excerpt || o.excerpt; o.body = d.body || o.body; }
    return o;
  };
})();
