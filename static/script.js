
"use strict";

const $ = id => document.getElementById(id);
const NS = "http://www.w3.org/2000/svg";

const number = new Intl.NumberFormat("pt-BR", {
    maximumFractionDigits: 12
});

const format = n => number.format(n);

let root = null;
let selected = null;
let nodes = new Map();
let edges = new Map();
let parents = new Map();

let width = 800;
let height = 500;
let scale = 1;
let autoFit = true;

let animation = 0;
let selectionVersion = 0;
let editing = null;
let busy = false;
let ready = false;

const labels = {
    preorder: "Pré-ordem · raiz → esquerda → direita",
    inorder: "Em ordem · esquerda → raiz → direita (diâmetros decrescentes)",
    postorder: "Pós-ordem · esquerda → direita → raiz",
    bfs: "BFS · visita por níveis"
};


// ==========================================
// COMUNICAÇÃO COM A API
// ==========================================

async function api(path, options = {}) {

    const response = await fetch(path, {
        ...options,
        headers: {
            "Content-Type": "application/json",
            ...options.headers
        }
    });

    const data = await response.json().catch(() => null);

    if (!response.ok) {
        throw new Error(
            typeof data?.detail === "string"
                ? data.detail
                : `Falha na requisição (HTTP ${response.status}).`
        );
    }

    return data;
}


function status(text, error = false) {

    $("status").textContent = text;

    $("status").classList.toggle("error", error);
}


function fail(error) {

    status(error.message || String(error), true);
}


function run(fn) {

    return (...args) =>
        Promise.resolve()
            .then(() => fn(...args))
            .catch(fail);
}


function setButtons() {

    document.querySelectorAll(".controls button").forEach(b => {
        b.disabled = busy || !ready;
    });

    for (const id of [
        "editButton",
        "deleteButton",
        "pathButton"
    ]) {
        $(id).disabled = busy || !ready || !selected;
    }

    $("saveButton").disabled = busy;
    $("cancelButton").disabled = busy;
}


// ==========================================
// VALIDAÇÃO DA ÁRVORE BINÁRIA DE BUSCA
// ==========================================

function showValidity(valid, balanced) {

    const el = $("balanceStatus");

    el.textContent = valid
        ? "● ABB válida"
        : "● ABB inválida";

    el.className = "pill " + (valid ? "good" : "bad");

    el.title = valid
        ? (
            balanced
                ? "Estrutura válida e balanceada."
                : "Estrutura válida, mesmo desbalanceada. A ABB não realiza rotações."
        )
        : "A estrutura viola as regras da árvore binária de busca.";
}


// ==========================================
// CARREGAR DADOS E ESTATÍSTICAS
// ==========================================

async function loadData(message) {

    animation++;
    selectionVersion++;

    ready = false;

    setButtons();

    const [data, stats] = await Promise.all([
        api("/api/tree"),
        api("/api/statistics")
    ]);

    root = data;
    selected = null;

    const fields = {
        totalNodes: stats.total_nodes,
        treeHeight: stats.height,
        totalLeaves: stats.leaves,
        totalEdges: stats.edges,
        totalLevels: stats.levels,
        rootFactor: stats.root_balance_factor
    };

    Object.entries(fields).forEach(([id, value]) => {
        $(id).textContent = value;
    });

    showValidity(stats.valid, stats.balanced);

    $("nodeDetails").textContent =
        "Selecione um corpo celeste.";

    $("traversalLog").replaceChildren();

    $("algorithmInfo").textContent =
        "Escolha um percurso para acompanhar o algoritmo.";

    draw();

    ready = true;

    setButtons();

    status(
        message ||
        `${stats.total_nodes} nós carregados. Selecione um corpo celeste.`
    );
}


// ==========================================
// ELEMENTOS VISUAIS SVG
// ==========================================

function svg(tag, attributes = {}) {

    const el = document.createElementNS(NS, tag);

    for (const [key, value] of Object.entries(attributes)) {

        el.setAttribute(key, value);
    }

    return el;
}


function svgText(x, y, text, css) {

    const el = svg("text", {
        x,
        y,
        class: css
    });

    el.textContent = text;

    return el;
}


const planetColors = new Map(Object.entries({

    Sol: "#ffc65b",
    Mercúrio: "#a6a09a",
    Vênus: "#dfb482",
    Terra: "#4f96e8",
    Marte: "#cf7552",
    Júpiter: "#cba17b",
    Saturno: "#d9bc87",
    Urano: "#8acbd9",
    Netuno: "#577bdc",
    Plutão: "#af998b"

}));


function color(node) {

    return planetColors.get(node.name) || ({

        Estrela: "#ffc65b",
        Planeta: "#62aaff",
        "Planeta Anão": "#ba9478",
        "Satélite Natural": "#b5bac8",
        Cometa: "#c0e7ff",
        Asteroide: "#aa9587"

    }[node.category] || "#a69bff");
}


function radius(node) {

    return ({

        Estrela: 26,
        Planeta: 22,
        "Planeta Anão": 17,
        "Satélite Natural": 13

    }[node.category] || 17);
}


// ==========================================
// ORGANIZAÇÃO VISUAL DA ÁRVORE
// ==========================================

function layout() {

    let index = 0;
    let maxDepth = 0;

    const items = [];

    function visit(node, depth, parent, side) {

        if (!node) return;

        maxDepth = Math.max(maxDepth, depth);

        visit(node.left, depth + 1, node, "E");

        items.push({

            node,
            parent,
            side,

            x: 90 + index++ * 122,
            y: 65 + depth * 125

        });

        visit(node.right, depth + 1, node, "D");
    }

    visit(root, 0, null, null);

    width = Math.max(800, index * 122 + 58);

    height = Math.max(490, maxDepth * 125 + 145);

    const shift = (width - (index * 122 + 58)) / 2;

    items.forEach(item => {
        item.x += shift;
    });

    return items;
}


// ==========================================
// DESENHAR A ÁRVORE BINÁRIA DE BUSCA
// ==========================================

function draw() {

    const canvas = $("treeSvg");

    canvas.replaceChildren();

    nodes.clear();
    edges.clear();
    parents.clear();

    const items = layout();

    const positions = new Map(
        items.map(item => [item.node.name, item])
    );

    canvas.setAttribute(
        "viewBox",
        `0 0 ${width} ${height}`
    );

    if (!items.length) {

        canvas.append(
            svgText(
                width / 2,
                height / 2,
                "Árvore vazia · cadastre o primeiro corpo celeste",
                "node-name"
            )
        );
    }

    for (const item of items) {

        if (!item.parent) continue;

        const parent = positions.get(item.parent.name);

        const y1 = parent.y + radius(parent.node) + 7;

        const y2 = item.y - radius(item.node) - 7;

        const edge = svg("path", {

            d: `M ${parent.x} ${y1} L ${item.x} ${y2}`,

            class: "tree-edge"

        });

        edges.set(item.node.name, edge);

        parents.set(
            item.node.name,
            item.parent.name
        );

        canvas.append(edge);

        canvas.append(

            svgText(

                (item.x + parent.x) / 2,

                (y1 + y2) / 2 - 5,

                item.side,

                "edge-label"

            )

        );
    }

    const defs = svg("defs");

    canvas.append(defs);

    items.forEach((item, index) => {

        const node = item.node;

        const r = radius(node);
        const c = color(node);

        const id = `body-gradient-${index}`;

        const gradient = svg("radialGradient", {

            id,
            cx: "30%",
            cy: "25%",
            r: "78%"

        });

        [

            ["0%", "#ffffff"],
            ["32%", c],
            ["100%", "#1b2033"]

        ].forEach(([offset, fill]) => {

            gradient.append(
                svg("stop", {
                    offset,
                    "stop-color": fill
                })
            );

        });

        defs.append(gradient);

        const group = svg("g", {

            class: "tree-node",

            transform: `translate(${item.x},${item.y})`,

            tabindex: "0",

            role: "button",

            "aria-label":
                `${node.name}, ${format(node.diameter)} quilômetros, fator ${node.balance_factor}`

        });

        group.append(
            svg("circle", {
                r: r + 8,
                class: "halo"
            })
        );

        if (node.name === "Saturno") {

            group.append(
                svg("ellipse", {

                    rx: r + 12,
                    ry: 7,
                    fill: "none",
                    stroke: c,
                    "stroke-width": 3,
                    transform: "rotate(-20)"

                })
            );
        }

        group.append(
            svg("circle", {
                r,
                fill: `url(#${id})`
            })
        );

        const title = svg("title");

        title.textContent =
            `${node.name} · ${format(node.diameter)} km · FB ${node.balance_factor}`;

        group.append(title);

        const short = node.name.length > 17

            ? node.name.slice(0, 16) + "…"

            : node.name;

        group.append(

            svgText(
                0,
                r + 16,
                short,
                "node-name"
            ),

            svgText(
                0,
                r + 31,
                `${format(node.diameter)} km`,
                "node-value"
            ),

            svgText(
                0,
                r + 45,
                `FB ${node.balance_factor}${node === root ? " · raiz" : ""}`,
                "node-factor"
            )

        );

        group.addEventListener(

            "click",

            run(() => selectNode(node.name, false))

        );

        group.addEventListener("keydown", event => {

            if (event.key === "Enter" || event.key === " ") {

                event.preventDefault();

                run(() => selectNode(node.name, false))();

            }
        });

        nodes.set(node.name, group);

        canvas.append(group);

    });

    if (autoFit) {

        fit();

    } else {

        applyScale();
    }
}


// ==========================================
// CONTROLE DE ZOOM
// ==========================================

function applyScale() {

    const el = $("treeSvg");

    el.style.width = `${width * scale}px`;

    el.style.height = `${height * scale}px`;

    $("zoomReset").textContent =
        `${Math.round(scale * 100)}% · Ajustar`;
}


function fit() {

    const el = $("treeViewport");

    autoFit = true;

    scale = Math.min(
        1,
        Math.max(
            0.15,
            Math.min(
                (el.clientWidth - 12) / width,
                (el.clientHeight - 12) / height
            )
        )
    );

    applyScale();

    el.scrollLeft = 0;
    el.scrollTop = 0;
}


function changeZoom(delta) {

    autoFit = false;

    scale = Math.min(
        3,
        Math.max(0.15, scale * delta)
    );

    applyScale();
}


function focusNode(name) {

    const el = nodes.get(name);

    if (!el) return;

    const viewport = $("treeViewport");

    const a = el.getBoundingClientRect();

    const b = viewport.getBoundingClientRect();

    if (
        a.left < b.left ||
        a.right > b.right ||
        a.top < b.top ||
        a.bottom > b.bottom
    ) {

        viewport.scrollTo({

            left: viewport.scrollLeft
                + a.left - b.left
                - (b.width - a.width) / 2,

            top: viewport.scrollTop
                + a.top - b.top
                - (b.height - a.height) / 2,

            behavior: "smooth"

        });
    }
}


// ==========================================
// INFORMAÇÕES DOS NÓS
// ==========================================

function detail(container, label, value) {

    const row = document.createElement("div");

    row.className = "detail-row";

    const key = document.createElement("span");

    const val = document.createElement("strong");

    key.textContent = label;

    val.textContent = value;

    row.append(key, val);

    container.append(row);
}


function displayDetails(node, scroll = true) {

    selected = node;

    nodes.forEach(el => {
        el.classList.remove("selected");
    });

    nodes.get(node.name)?.classList.add("selected");

    const box = $("nodeDetails");

    box.replaceChildren();

    const name = document.createElement("h2");

    const diameter = document.createElement("p");

    const description = document.createElement("p");

    name.textContent = node.name;

    diameter.className = "big-value";

    diameter.textContent = `${format(node.diameter)} km`;

    description.textContent =
        node.description || "Sem descrição.";

    box.append(name, diameter, description);

    const information = [

        ["Categoria", node.category],

        ["Nó pai", node.parent ?? "Nenhum"],

        ["Filho esquerdo (maior)", node.left ?? "Nenhum"],

        ["Filho direito (menor)", node.right ?? "Nenhum"],

        ["Filhos", node.children.length],

        ["Profundidade", node.depth],

        ["Altura (arestas)", node.height],

        ["Fator de balanceamento", node.balance_factor],

        ["É raiz?", node.is_root ? "Sim" : "Não"],

        ["É folha?", node.is_leaf ? "Sim" : "Não"]

    ];

    for (const [key, value] of information) {

        detail(box, key, value);
    }

    const path = document.createElement("p");

    path.className = "path";

    path.textContent = node.path.join(" → ");

    box.append(path);

    setButtons();

    if (scroll) focusNode(node.name);
}


// ==========================================
// BUSCA POR NOME
// ==========================================

async function selectNode(name, scroll = true) {

    if (busy || !ready) return;

    const version = ++selectionVersion;

    const node = await api(
        "/api/search/" + encodeURIComponent(name)
    );

    if (version !== selectionVersion) return;

    displayDetails(node, scroll);

    status(`${node.name} selecionado.`);
}


// ==========================================
// ANIMAÇÕES DOS PERCURSOS
// ==========================================

function clearHighlights(message = true) {

    animation++;

    nodes.forEach(el => {

        el.classList.remove("visited", "current");

    });

    edges.forEach(el => {

        el.classList.remove("active");

    });

    $("traversalLog").replaceChildren();

    $("algorithmInfo").textContent =
        "Escolha um percurso para acompanhar o algoritmo.";

    if (message) {

        status("Destaques removidos.");
    }
}


const sleep = ms =>
    new Promise(resolve => setTimeout(resolve, ms));


function logVisit(name, index, diameter) {

    const item = document.createElement("div");

    item.className = "log-item";

    item.textContent =
        `${index + 1}. ${name}` +
        (
            diameter !== undefined
                ? " · " + format(diameter) + " km"
                : ""
        );

    const log = $("traversalLog");

    log.append(item);

    log.scrollTop = log.scrollHeight;
}


async function animate(
    names,
    token,
    diameters = [],
    heading = "Percurso"
) {

    for (let i = 0; i < names.length; i++) {

        if (token !== animation) return false;

        nodes.forEach(el => {

            el.classList.remove("current");

        });

        const name = names[i];

        nodes.get(name)?.classList.add(
            "current",
            "visited"
        );

        focusNode(name);

        for (const [child, parent] of parents) {

            if (
                nodes.get(child)?.classList.contains("visited") &&
                nodes.get(parent)?.classList.contains("visited")
            ) {

                edges.get(child)?.classList.add("active");

            }
        }

        logVisit(name, i, diameters[i]);

        status(
            `${heading}: ${name} (${i + 1}/${names.length})`
        );

        await sleep(Number($("speed").value));
    }

    if (token !== animation) return false;

    nodes.forEach(el => {

        el.classList.remove("current");

    });

    return true;
}


// ==========================================
// PRÉ-ORDEM, EM ORDEM, PÓS-ORDEM E BFS
// ==========================================

async function traversal(algorithm) {

    clearHighlights(false);

    const token = animation;

    $("algorithmInfo").textContent = labels[algorithm];

    const result = await api(
        "/api/traversal/" + algorithm
    );

    if (token !== animation) return;

    if (
        await animate(
            result.nodes,
            token,
            result.diameters,
            result.description
        )
    ) {

        status(
            `${result.description} concluído: ${result.total} nós visitados.`
        );
    }
}


// ==========================================
// BUSCA BINÁRIA POR DIÂMETRO
// ==========================================

async function binarySearch(diameter) {

    if (!Number.isFinite(diameter) || diameter <= 0) {

        throw new Error("Informe um diâmetro positivo.");
    }

    clearHighlights(false);

    const token = animation;

    $("algorithmInfo").textContent =
        "Busca binária: compara a chave e segue à esquerda se for maior, ou à direita se for menor.";

    const result = await api(

        "/api/search-diameter/" +
        encodeURIComponent(diameter)

    );

    if (token !== animation) return;

    if (
        !await animate(
            result.visited,
            token,
            [],
            "Busca binária"
        )
    ) return;

    if (result.found) {

        selectionVersion++;

        displayDetails(result.node);

        status(
            `Encontrado: ${result.node.name}. ${result.comparisons} comparações.`
        );

    } else {

        status(
            `Diâmetro não encontrado. ${result.comparisons} comparações.`,
            true
        );
    }
}


// ==========================================
// IDENTIFICAR FOLHAS
// ==========================================

async function leaves() {

    clearHighlights(false);

    const token = animation;

    const result = await api("/api/leaves");

    if (token !== animation) return;

    result.forEach((node, index) => {

        nodes.get(node.name)?.classList.add("visited");

        logVisit(node.name, index, node.diameter);

    });

    $("algorithmInfo").textContent =
        "Folhas são os nós sem filho esquerdo e sem filho direito.";

    status(`${result.length} folhas identificadas.`);
}


// ==========================================
// CAMINHO ENTRE A RAIZ E UM NÓ
// ==========================================

async function path() {

    if (!selected) return;

    const name = selected.name;

    clearHighlights(false);

    const token = animation;

    const result = await api(

        "/api/path/" + encodeURIComponent(name)

    );

    if (token !== animation) return;

    $("algorithmInfo").textContent =
        "Caminho único da raiz ao nó selecionado.";

    if (
        await animate(
            result.path,
            token,
            [],
            "Caminho"
        )
    ) {

        status(
            `${result.path.join(" → ")} · ${result.distance} arestas`
        );
    }
}


// ==========================================
// FORMULÁRIO DE CADASTRO E EDIÇÃO
// ==========================================

function openForm(edit = false) {

    if (busy || !ready || (edit && !selected)) return;

    editing = edit ? { ...selected } : null;

    $("nodeForm").reset();

    $("formError").textContent = "";

    $("dialogTitle").textContent = edit

        ? "Editar corpo celeste"

        : "Cadastrar corpo celeste";

    if (edit) {

        $("nameField").value = editing.name;

        $("diameterField").value = editing.diameter;

        const field = $("categoryField");

        if (
            !Array.from(field.options).some(
                option => option.value === editing.category
            )
        ) {

            field.add(new Option(editing.category));

        }

        field.value = editing.category;

        $("descriptionField").value =
            editing.description || "";
    }

    $("nodeDialog").showModal();
}


async function mutate(fn) {

    if (busy) return;

    busy = true;

    clearHighlights(false);

    selectionVersion++;

    setButtons();

    try {

        return await fn();

    } finally {

        busy = false;

        setButtons();
    }
}


// ==========================================
// INSERIR OU EDITAR UM NÓ
// ==========================================

async function saveNode(event) {

    event.preventDefault();

    if (busy) return;

    const body = {

        name: $("nameField").value.trim(),

        diameter: Number($("diameterField").value),

        category: $("categoryField").value,

        description: $("descriptionField").value

    };

    if (
        !body.name ||
        body.name.includes("/") ||
        !Number.isFinite(body.diameter) ||
        body.diameter <= 0
    ) {

        $("formError").textContent =
            "Informe um nome sem barras e um diâmetro positivo.";

        return;
    }

    $("formError").textContent = "";

    try {

        await mutate(async () => {

            const result = await api(

                editing

                    ? "/api/nodes/" +
                        encodeURIComponent(editing.name)

                    : "/api/nodes",

                {

                    method: editing ? "PUT" : "POST",

                    body: JSON.stringify(body)

                }
            );

            $("nodeDialog").close();

            await loadData(result.message);

            const node = await api(

                "/api/search/" +
                encodeURIComponent(body.name)

            );

            displayDetails(node);

            status(result.message);

        });

    } catch (error) {

        if ($("nodeDialog").open) {

            $("formError").textContent = error.message;

        }

        fail(error);
    }
}


// ==========================================
// REMOVER UM NÓ
// ==========================================

async function removeNode() {

    if (!selected || busy) return;

    const name = selected.name;

    if (
        !confirm(
            `Remover ${name}? Somente este corpo será excluído; os demais nós serão preservados, mantendo a ordenação da ABB.`
        )
    ) return;

    await mutate(async () => {

        const result = await api(

            "/api/nodes/" + encodeURIComponent(name),

            {
                method: "DELETE"
            }

        );

        await loadData(result.message);

    });
}


// ==========================================
// RESTAURAR CATÁLOGO INICIAL
// ==========================================

async function reset() {

    if (
        busy ||
        !confirm(
            "Restaurar o catálogo inicial? Os cadastros personalizados serão apagados."
        )
    ) return;

    await mutate(async () => {

        const result = await api(

            "/api/reset",

            {
                method: "POST"
            }

        );

        await loadData(result.message);

    });
}


// ==========================================
// VALIDAR ESTRUTURA ABB
// ==========================================

async function validate() {

    const result = await api("/api/validate");

    showValidity(
        result.valid,
        result.balanced
    );

    status(
        result.message,
        !result.valid
    );
}


// ==========================================
// EVENTOS DA INTERFACE
// ==========================================

$("searchForm").addEventListener("submit", event => {

    event.preventDefault();

    run(() =>

        selectNode($("searchInput").value.trim())

    )();

});


$("diameterForm").addEventListener("submit", event => {

    event.preventDefault();

    run(() =>

        binarySearch(Number($("diameterInput").value))

    )();

});


document.querySelectorAll("[data-algorithm]").forEach(button => {

    button.onclick = run(() =>

        traversal(button.dataset.algorithm)

    );

});


$("addButton").onclick = () => openForm();

$("editButton").onclick = () => openForm(true);

$("deleteButton").onclick = run(removeNode);

$("nodeForm").addEventListener("submit", saveNode);

$("cancelButton").onclick = () => $("nodeDialog").close();


$("nodeDialog").addEventListener("cancel", event => {

    if (busy) event.preventDefault();

});


$("leavesButton").onclick = run(leaves);

$("pathButton").onclick = run(path);

$("clearButton").onclick = () => clearHighlights();

$("validateButton").onclick = run(validate);

$("resetButton").onclick = run(reset);


$("zoomOut").onclick = () => changeZoom(1 / 1.2);

$("zoomIn").onclick = () => changeZoom(1.2);

$("zoomReset").onclick = fit;


$("speed").oninput = () => {

    $("speedLabel").textContent =
        $("speed").value + " ms";

};


window.addEventListener("resize", () => {

    if (autoFit) fit();

});


// ==========================================
// INICIALIZAÇÃO
// ==========================================

setButtons();

loadData().catch(fail);
