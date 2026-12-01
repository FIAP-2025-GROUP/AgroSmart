const $ = (id) => document.getElementById(id);
const esc = (texto) =>
  String(texto ?? "").replace(/[&<>"']/g, (c) =>
    ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

function cartao(item, diagnosticos) {
  const local = [item.propriedade, item.talhao].filter(Boolean).join(" · talhão ");
  return `<article class="item vidro">
    <img src="/api/historico/${item.id}/miniatura" alt="Foto do laudo ${item.id}">
    <div>
      <h3>#${item.id} · ${esc(item.diagnostico)}</h3>
      <p>${esc(item.especie)} · ${esc(item.condicao)} · ${esc(item.motor)} · confiança ${esc(item.confianca_texto)}</p>
      <p>${esc(local || "local não informado")} · ${esc(item.data_hora)}</p>
      <p>${esc(item.sintomas)}</p>
      <form data-id="${item.id}">
        <select name="decisao" aria-label="Decisão">
          <option value="confirmado">Confirmar</option>
          <option value="corrigido">Corrigir</option>
          <option value="nova_foto">Pedir outra foto</option>
        </select>
        <select name="condicao" aria-label="Condição corrigida">
          <option value="doente">doente</option>
          <option value="saudável">saudável</option>
        </select>
        <input name="diagnostico_corrigido" list="diagnosticos" placeholder="Diagnóstico correto" maxlength="120">
        <input name="comentario" placeholder="Comentário" maxlength="500">
        <button class="botao" type="submit">Salvar</button>
      </form>
    </div>
  </article>`;
}

// Os campos de correção só aparecem quando a decisão é "corrigido".
function ajustar(form) {
  const corrigindo = form.decisao.value === "corrigido";
  form.condicao.hidden = !corrigindo;
  form.diagnostico_corrigido.hidden = !corrigindo;
}

async function carregar() {
  const resposta = await fetch("/api/revisao/fila", { cache: "no-store" });
  if (!resposta.ok) { $("estado").textContent = "Não foi possível carregar a fila."; return; }
  const { itens, diagnosticos } = await resposta.json();
  $("estado").textContent = itens.length ? `${itens.length} laudo(s) na fila.` : "Nada para revisar.";
  $("fila").innerHTML = itens.map((i) => cartao(i, diagnosticos)).join("") +
    `<datalist id="diagnosticos">${diagnosticos.map((d) => `<option value="${esc(d)}">`).join("")}</datalist>`;
  document.querySelectorAll("#fila form").forEach(ajustar);
}

$("revisor").value = localStorage.getItem("agrosmart-revisor") || "";
$("fila").addEventListener("change", (e) => e.target.form && ajustar(e.target.form));
$("fila").addEventListener("submit", async (evento) => {
  evento.preventDefault();
  const form = evento.target;
  const revisor = $("revisor").value.trim();
  if (!revisor) { $("estado").textContent = "Informe seu nome antes de salvar."; $("revisor").focus(); return; }
  localStorage.setItem("agrosmart-revisor", revisor);
  const corpo = new FormData(form);
  corpo.append("revisor", revisor);
  const resposta = await fetch(`/api/revisao/${form.dataset.id}`, { method: "POST", body: corpo });
  if (!resposta.ok) {
    const erro = await resposta.json().catch(() => ({}));
    $("estado").textContent = erro.detail || `Erro ${resposta.status}`;
    return;
  }
  await carregar();
});

carregar();
