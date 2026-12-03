"use strict";
const $ = id => document.getElementById(id);
const NS = "http://www.w3.org/2000/svg";
const number = new Intl.NumberFormat("pt-BR", {maximumFractionDigits: 12});
const format = n => number.format(n);
let root = null, selected = null, nodes = new Map(), edges = new Map(), parents = new Map();
let width = 800, height = 500, scale = 1, autoFit = true;
let animation = 0, selectionVersion = 0, editing = null, busy = false, ready = false;
const labels = {preorder:"Pré-ordem · raiz → esquerda → direita", inorder:"Em ordem · esquerda → raiz → direita (diâmetros decrescentes)", postorder:"Pós-ordem · esquerda → direita → raiz", bfs:"BFS · visita por níveis"};

async function api(path, options = {}) {
  const response = await fetch(path, {...options, headers:{"Content-Type":"application/json", ...options.headers}});
  const data = await response.json().catch(() => null);
  if (!response.ok) throw new Error(typeof data?.detail === "string" ? data.detail : `Falha na requisição (HTTP ${response.status}).`);
  return data;
}
function status(text, error = false) { $("status").textContent = text; $("status").classList.toggle("error", error); }
function fail(error) { status(error.message || String(error), true); }
function run(fn) { return (...args) => Promise.resolve().then(() => fn(...args)).catch(fail); }
function setButtons() {
  document.querySelectorAll(".controls button").forEach(b => b.disabled = busy || !ready);
  for (const id of ["editButton","deleteButton","pathButton"]) $(id).disabled = busy || !ready || !selected;
  $("saveButton").disabled = busy;
  $("cancelButton").disabled = busy;
}
function showBalance(valid) {
  const el = $("balanceStatus"); el.textContent = valid ? "● AVL balanceada" : "● AVL inválida";
  el.className = "pill " + (valid ? "good" : "bad");
}
function showRotations(rotations, emptyText = "Nenhuma rotação necessária na última operação.") {
  const el = $("rotationLog"); el.replaceChildren();
  if (!rotations?.length) { el.textContent = emptyText; return; }
  rotations.forEach((r,i) => {
    const item = document.createElement("div"); item.className = "log-item";
    item.textContent = `${i+1}. ${r.type}: ${r.pivot} → ${r.new_root}`; el.append(item);
  });
}
async function loadData(rotations, message) {
  animation++; selectionVersion++; ready = false; setButtons();
  const [data, stats] = await Promise.all([api("/api/tree"), api("/api/statistics")]);
  root = data; selected = null;
  const fields = {totalNodes:stats.total_nodes, treeHeight:stats.height, totalLeaves:stats.leaves, totalEdges:stats.edges, totalLevels:stats.levels, rootFactor:stats.root_balance_factor};
  Object.entries(fields).forEach(([id,v]) => $(id).textContent = v);
  showBalance(stats.balanced);
  $("nodeDetails").textContent = "Selecione um corpo celeste.";
  $("traversalLog").replaceChildren(); $("algorithmInfo").textContent = "Escolha um percurso para acompanhar o algoritmo.";
  draw();
  if (rotations !== undefined) showRotations(rotations);
  ready = true; setButtons(); status(message || `${stats.total_nodes} nós carregados. Selecione um corpo celeste.`);
}

function svg(tag, attributes = {}) {
  const el = document.createElementNS(NS, tag);
  for (const [key,val] of Object.entries(attributes)) el.setAttribute(key,val);
  return el;
}
function svgText(x,y,text,css) { const el = svg("text", {x,y,class:css}); el.textContent = text; return el; }
const planetColors = new Map(Object.entries({Sol:"#ffc65b",Mercúrio:"#a6a09a",Vênus:"#dfb482",Terra:"#4f96e8",Marte:"#cf7552",Júpiter:"#cba17b",Saturno:"#d9bc87",Urano:"#8acbd9",Netuno:"#577bdc",Plutão:"#af998b"}));
function color(n) {return planetColors.get(n.name) || ({Estrela:"#ffc65b",Planeta:"#62aaff","Planeta Anão":"#ba9478","Satélite Natural":"#b5bac8",Cometa:"#c0e7ff",Asteroide:"#aa9587"}[n.category] || "#a69bff");}
function radius(n) {return ({Estrela:26,Planeta:22,"Planeta Anão":17,"Satélite Natural":13}[n.category] || 17);}
function layout() {
  // Percurso em ordem: a subárvore esquerda fica sempre à esquerda,
  // inclusive quando o nó possui apenas um filho.
  let index = 0, maxDepth = 0; const items = [];
  function visit(n, depth, parent, side) {
    if (!n) return;
    maxDepth = Math.max(maxDepth,depth);
    visit(n.left,depth+1,n,"E");
    items.push({node:n,parent,side,x:90+index++*122,y:65+depth*125});
    visit(n.right,depth+1,n,"D");
  }
  visit(root,0,null,null);
  width = Math.max(800, index*122+58); height = Math.max(490, maxDepth*125+145);
  const shift = (width-(index*122+58))/2;
  items.forEach(p => p.x += shift);
  return items;
}
function draw() {
  const canvas = $("treeSvg"); canvas.replaceChildren(); nodes.clear(); edges.clear(); parents.clear();
  const items = layout(); const positions = new Map(items.map(p=>[p.node.name,p]));
  canvas.setAttribute("viewBox",`0 0 ${width} ${height}`);
  if (!items.length) canvas.append(svgText(width/2,height/2,"Árvore vazia · cadastre o primeiro corpo celeste","node-name"));
  for (const p of items) {
    if (!p.parent) continue;
    const q = positions.get(p.parent.name);
    const y1=q.y+radius(q.node)+7, y2=p.y-radius(p.node)-7;
    const edge = svg("path",{d:`M ${q.x} ${y1} L ${p.x} ${y2}`,class:"tree-edge"});
    edges.set(p.node.name,edge); parents.set(p.node.name,p.parent.name); canvas.append(edge);
    canvas.append(svgText((p.x+q.x)/2,(y1+y2)/2-5,p.side,"edge-label"));
  }
  const defs=svg("defs"); canvas.append(defs);
  items.forEach((p,i)=>{
    const n=p.node, r=radius(n), c=color(n), id=`body-gradient-${i}`;
    const gradient=svg("radialGradient",{id,cx:"30%",cy:"25%",r:"78%"});
    [["0%","#ffffff"],["32%",c],["100%","#1b2033"]].forEach(([offset,fill])=>gradient.append(svg("stop",{offset,"stop-color":fill})));
    defs.append(gradient);
    const g=svg("g",{class:"tree-node",transform:`translate(${p.x},${p.y})`,tabindex:"0",role:"button","aria-label":`${n.name}, ${format(n.diameter)} quilômetros, fator ${n.balance_factor}`});
    g.append(svg("circle",{r:r+8,class:"halo"}));
    if(n.name==="Saturno")g.append(svg("ellipse",{rx:r+12,ry:7,fill:"none",stroke:c,"stroke-width":3,transform:"rotate(-20)"}));
    g.append(svg("circle",{r,fill:`url(#${id})`}));
    const title=svg("title"); title.textContent=`${n.name} · ${format(n.diameter)} km · FB ${n.balance_factor}`; g.append(title);
    const short=n.name.length>17?n.name.slice(0,16)+"…":n.name;
    g.append(svgText(0,r+16,short,"node-name"),svgText(0,r+31,`${format(n.diameter)} km`,"node-value"),svgText(0,r+45,`FB ${n.balance_factor}${n===root?" · raiz":""}`,"node-factor"));
    g.addEventListener("click",run(()=>selectNode(n.name,false)));
    g.addEventListener("keydown",e=>{if(e.key==="Enter"||e.key===" "){e.preventDefault();run(()=>selectNode(n.name,false))();}});
    nodes.set(n.name,g); canvas.append(g);
  });
  if(autoFit) fit(); else applyScale();
}
function applyScale() {const el=$("treeSvg");el.style.width=`${width*scale}px`;el.style.height=`${height*scale}px`;$("zoomReset").textContent=`${Math.round(scale*100)}% · Ajustar`;}
function fit(){const el=$("treeViewport");autoFit=true;scale=Math.min(1,Math.max(.15,Math.min((el.clientWidth-12)/width,(el.clientHeight-12)/height)));applyScale();el.scrollLeft=0;el.scrollTop=0;}
function changeZoom(delta){autoFit=false;scale=Math.min(3,Math.max(.15,scale*delta));applyScale();}
function focusNode(name){const el=nodes.get(name);if(!el)return;const viewport=$("treeViewport"), a=el.getBoundingClientRect(),b=viewport.getBoundingClientRect();if(a.left<b.left||a.right>b.right||a.top<b.top||a.bottom>b.bottom)viewport.scrollTo({left:viewport.scrollLeft+a.left-b.left-(b.width-a.width)/2,top:viewport.scrollTop+a.top-b.top-(b.height-a.height)/2,behavior:"smooth"});}
function detail(container,label,value){const row=document.createElement("div");row.className="detail-row";const key=document.createElement("span"),val=document.createElement("strong");key.textContent=label;val.textContent=value;row.append(key,val);container.append(row);}
function displayDetails(node, scroll=true){
  selected=node; nodes.forEach(el=>el.classList.remove("selected"));nodes.get(node.name)?.classList.add("selected");
  const box=$("nodeDetails");box.replaceChildren();const name=document.createElement("h2"),diam=document.createElement("p"),description=document.createElement("p");
  name.textContent=node.name;diam.className="big-value";diam.textContent=`${format(node.diameter)} km`;description.textContent=node.description||"Sem descrição.";box.append(name,diam,description);
  for(const [k,v] of [["Categoria",node.category],["Nó pai",node.parent??"Nenhum"],["Filho esquerdo (maior)",node.left??"Nenhum"],["Filho direito (menor)",node.right??"Nenhum"],["Filhos",node.children.length],["Profundidade",node.depth],["Altura (arestas)",node.height],["Fator de balanceamento",node.balance_factor],["É raiz?",node.is_root?"Sim":"Não"],["É folha?",node.is_leaf?"Sim":"Não"]])detail(box,k,v);
  const path=document.createElement("p");path.className="path";path.textContent=node.path.join(" → ");box.append(path);setButtons();if(scroll)focusNode(node.name);
}
async function selectNode(name,scroll=true){if(busy||!ready)return;const version=++selectionVersion;const n=await api("/api/search/"+encodeURIComponent(name));if(version!==selectionVersion)return;displayDetails(n,scroll);status(`${n.name} selecionado.`);}

function clearHighlights(message=true){animation++;nodes.forEach(el=>el.classList.remove("visited","current"));edges.forEach(el=>el.classList.remove("active"));$("traversalLog").replaceChildren();$("algorithmInfo").textContent="Escolha um percurso para acompanhar o algoritmo.";if(message)status("Destaques removidos.");}
const sleep=ms=>new Promise(resolve=>setTimeout(resolve,ms));
function logVisit(name,i,diameter){const item=document.createElement("div");item.className="log-item";item.textContent=`${i+1}. ${name}${diameter!==undefined?" · "+format(diameter)+" km":""}`;const log=$("traversalLog");log.append(item);log.scrollTop=log.scrollHeight;}
async function animate(names, token, diameters=[], heading="Percurso"){
  for(let i=0;i<names.length;i++){
    if(token!==animation)return false;
    nodes.forEach(el=>el.classList.remove("current"));const name=names[i];nodes.get(name)?.classList.add("current","visited");focusNode(name);
    for(const [child,parent] of parents){if(nodes.get(child)?.classList.contains("visited")&&nodes.get(parent)?.classList.contains("visited"))edges.get(child)?.classList.add("active");}logVisit(name,i,diameters[i]);status(`${heading}: ${name} (${i+1}/${names.length})`);await sleep(Number($("speed").value));
  }
  if(token!==animation)return false;nodes.forEach(el=>el.classList.remove("current"));return true;
}
async function traversal(algorithm){clearHighlights(false);const token=animation;$("algorithmInfo").textContent=labels[algorithm];const result=await api("/api/traversal/"+algorithm);if(token!==animation)return;if(await animate(result.nodes,token,result.diameters,result.description))status(`${result.description} concluído: ${result.total} nós visitados.`);}
async function binarySearch(diameter){if(!Number.isFinite(diameter)||diameter<=0)throw new Error("Informe um diâmetro positivo.");clearHighlights(false);const token=animation;$("algorithmInfo").textContent="Busca binária: compara a chave e segue à esquerda se for maior, ou à direita se for menor.";const result=await api("/api/search-diameter/"+encodeURIComponent(diameter));if(token!==animation)return;if(!await animate(result.visited,token,[],"Busca binária"))return;if(result.found){selectionVersion++;displayDetails(result.node);status(`Encontrado: ${result.node.name}. ${result.comparisons} comparações.`);}else status(`Diâmetro não encontrado. ${result.comparisons} comparações.`,true);}
async function leaves(){clearHighlights(false);const token=animation;const result=await api("/api/leaves");if(token!==animation)return;result.forEach((n,i)=>{nodes.get(n.name)?.classList.add("visited");logVisit(n.name,i,n.diameter);});$("algorithmInfo").textContent="Folhas são os nós sem filho esquerdo e sem filho direito.";status(`${result.length} folhas identificadas.`);}
async function path(){if(!selected)return;const name=selected.name;clearHighlights(false);const token=animation;const result=await api("/api/path/"+encodeURIComponent(name));if(token!==animation)return;$("algorithmInfo").textContent="Caminho único da raiz ao nó selecionado.";if(await animate(result.path,token,[],"Caminho"))status(`${result.path.join(" → ")} · ${result.distance} arestas`);}

function openForm(edit=false){if(busy||!ready||(edit&&!selected))return;editing=edit?{...selected}:null;$("nodeForm").reset();$("formError").textContent="";$("dialogTitle").textContent=edit?"Editar corpo celeste":"Cadastrar corpo celeste";if(edit){$("nameField").value=editing.name;$("diameterField").value=editing.diameter;const field=$("categoryField");if(!Array.from(field.options).some(o=>o.value===editing.category))field.add(new Option(editing.category));field.value=editing.category;$("descriptionField").value=editing.description||"";}$("nodeDialog").showModal();}
async function mutate(fn){if(busy)return;busy=true;clearHighlights(false);selectionVersion++;setButtons();try{return await fn();}finally{busy=false;setButtons();}}
async function saveNode(event){event.preventDefault();if(busy)return;const body={name:$("nameField").value.trim(),diameter:Number($("diameterField").value),category:$("categoryField").value,description:$("descriptionField").value};if(!body.name||body.name.includes("/")||!Number.isFinite(body.diameter)||body.diameter<=0){$("formError").textContent="Informe um nome sem barras e um diâmetro positivo.";return;}
  $("formError").textContent="";
  try{await mutate(async()=>{const result=await api(editing?"/api/nodes/"+encodeURIComponent(editing.name):"/api/nodes",{method:editing?"PUT":"POST",body:JSON.stringify(body)});$("nodeDialog").close();await loadData(result.rotations,result.message);const node=await api("/api/search/"+encodeURIComponent(body.name));displayDetails(node);status(`${result.message} Rotações: ${result.rotations?.length??0}.`);});}catch(error){if($("nodeDialog").open)$("formError").textContent=error.message;fail(error);}}
async function removeNode(){if(!selected||busy)return;const name=selected.name;if(!confirm(`Remover ${name}? Somente este corpo será excluído; a AVL reorganizará os outros nós.`))return;await mutate(async()=>{const result=await api("/api/nodes/"+encodeURIComponent(name),{method:"DELETE"});await loadData(result.rotations,`${result.message} Rotações: ${result.rotations?.length??0}.`);});}
async function reset(){if(busy||!confirm("Restaurar o catálogo inicial? Os cadastros personalizados da AVL serão apagados."))return;await mutate(async()=>{const result=await api("/api/reset",{method:"POST"});await loadData([],result.message);showRotations([],"Catálogo inicial restaurado.");});}
async function validate(){const result=await api("/api/validate");showBalance(result.valid);status(result.message,!result.valid);}

$("searchForm").addEventListener("submit",e=>{e.preventDefault();run(()=>selectNode($("searchInput").value.trim()))();});
$("diameterForm").addEventListener("submit",e=>{e.preventDefault();run(()=>binarySearch(Number($("diameterInput").value)))();});
document.querySelectorAll("[data-algorithm]").forEach(b=>b.onclick=run(()=>traversal(b.dataset.algorithm)));
$("addButton").onclick=()=>openForm();$("editButton").onclick=()=>openForm(true);$("deleteButton").onclick=run(removeNode);$("nodeForm").addEventListener("submit",saveNode);$("cancelButton").onclick=()=>$("nodeDialog").close();$("nodeDialog").addEventListener("cancel",e=>{if(busy)e.preventDefault();});
$("leavesButton").onclick=run(leaves);$("pathButton").onclick=run(path);$("clearButton").onclick=()=>clearHighlights();$("validateButton").onclick=run(validate);$("resetButton").onclick=run(reset);
$("zoomOut").onclick=()=>changeZoom(1/1.2);$("zoomIn").onclick=()=>changeZoom(1.2);$("zoomReset").onclick=fit;$("speed").oninput=()=>$("speedLabel").textContent=$("speed").value+" ms";
window.addEventListener("resize",()=>{if(autoFit)fit();});
setButtons();loadData().catch(fail);
