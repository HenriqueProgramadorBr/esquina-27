// Aprimoramento progressivo: sem JavaScript a lista, a equipe e os horários continuam visíveis.
document.documentElement.classList.add('js');

const $ = (s, raiz = document) => raiz.querySelector(s);
const $$ = (s, raiz = document) => [...raiz.querySelectorAll(s)];

// Horários demonstrativos, por dia da semana (0 = domingo): [abre, fecha]
const EXPEDIENTE = { 2: [10, 20], 3: [10, 20], 4: [10, 20], 5: [10, 20], 6: [9, 18] };

// Menu móvel
const botaoMenu = $('.menu-botao');
const menu = $('#menu');
function alternarMenu(abrir) {
  botaoMenu.setAttribute('aria-expanded', String(abrir));
  botaoMenu.textContent = abrir ? 'Fechar' : 'Menu';
  menu.classList.toggle('aberto', abrir);
  $$('main, footer, .barra-agendar').forEach((el) => { el.inert = abrir; });
}
botaoMenu.hidden = false;
botaoMenu.addEventListener('click', () => alternarMenu(botaoMenu.getAttribute('aria-expanded') !== 'true'));
menu.addEventListener('click', (e) => { if (e.target.closest('a')) alternarMenu(false); });
document.addEventListener('keydown', (e) => {
  if (e.key === 'Escape' && menu.classList.contains('aberto')) {
    alternarMenu(false);
    botaoMenu.focus();
  }
});
matchMedia('(max-width: 859px)').addEventListener('change', () => alternarMenu(false));

// Estado aberto/fechado e dia atual (relógio do visitante)
const agora = new Date();
const hoje = EXPEDIENTE[agora.getDay()];
const aberto = Boolean(hoje) && agora.getHours() >= hoje[0] && agora.getHours() < hoje[1];
const estado = $('[data-estado]');
estado.textContent = aberto ? `Aberto agora, até ${hoje[1]}h (demonstrativo)` : 'Fechado agora (demonstrativo)';
estado.classList.toggle('aberto', aberto);
$(`tr[data-dia="${agora.getDay()}"]`).classList.add('hoje');
$(`tr[data-dia="${agora.getDay()}"] th`).insertAdjacentHTML('beforeend', '<span class="oculto"> (hoje)</span>');

// Soma dos serviços
const caixas = $$('.item input');
const total = $('[data-total]');
const escolhidos = () => caixas.filter((c) => c.checked);
function resumo() {
  const lista = escolhidos();
  if (!lista.length) return 'Nenhum serviço marcado';
  const min = lista.reduce((s, c) => s + Number(c.dataset.min), 0);
  const preco = lista.reduce((s, c) => s + Number(c.dataset.preco), 0);
  return `${lista.length} ${lista.length > 1 ? 'serviços' : 'serviço'} · ${min} min · R$ ${preco}`;
}
const atualizar = () => { total.textContent = resumo(); };
caixas.forEach((c) => c.addEventListener('change', atualizar));
atualizar();

// Galeria
const trilho = $('.trilho');
$('.setas').hidden = false;
$$('[data-rolar]').forEach((b) => b.addEventListener('click', () => {
  trilho.scrollBy({ left: Number(b.dataset.rolar) * $('li', trilho).offsetWidth });
}));

// Agendamento demonstrativo
const agenda = $('.agenda');
const form = $('form', agenda);
const { nome, data, hora } = form.elements;
const confirmacao = $('.confirmacao', form);
const iso = (d) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
const diaDaSemana = (valor) => new Date(`${valor}T12:00:00`).getDay();

$$('[data-agendar]').forEach((b) => {
  b.hidden = false;
  b.addEventListener('click', () => {
    alternarMenu(false);
    const nomes = escolhidos().map((c) => c.value).join(', ');
    $('[data-escolhidos]', agenda).textContent = nomes ? `${nomes}. ${resumo()}.` : 'Nenhum serviço marcado: você pode escolher na cadeira.';
    confirmacao.textContent = '';
    data.min = iso(new Date());
    agenda.showModal();
  });
});
$('[data-fechar]', agenda).addEventListener('click', () => agenda.close());

function preencherHorarios() {
  const exp = data.value ? EXPEDIENTE[diaDaSemana(data.value)] : null;
  const ehHoje = data.value === iso(new Date());
  const opcoes = [];
  if (exp) {
    for (let h = exp[0]; h < exp[1]; h += 1) {
      if (!ehHoje || h > new Date().getHours()) opcoes.push(`${String(h).padStart(2, '0')}:00`);
    }
  }
  hora.replaceChildren(new Option(opcoes.length ? 'Escolha' : 'Sem horários nesse dia', ''), ...opcoes.map((o) => new Option(o)));
}

function erroDe(campo) {
  if (campo === nome && nome.value.trim().length < 2) return 'Digite seu nome.';
  if (campo === data) {
    if (!data.value) return 'Escolha um dia.';
    if (data.value < iso(new Date())) return 'Esse dia já passou.';
    if (!EXPEDIENTE[diaDaSemana(data.value)]) return 'Fechado aos domingos e segundas.';
  }
  if (campo === hora && !hora.value) return 'Escolha um horário.';
  return '';
}
function validar(campo) {
  const erro = erroDe(campo);
  campo.setAttribute('aria-invalid', String(Boolean(erro)));
  $(`#e-${campo.id}`).textContent = erro;
  return !erro;
}
data.addEventListener('change', () => { preencherHorarios(); validar(data); });
form.addEventListener('input', () => { confirmacao.textContent = ''; });
form.addEventListener('submit', (e) => {
  e.preventDefault();
  const invalidos = [nome, data, hora].filter((c) => !validar(c));
  if (invalidos.length) { invalidos[0].focus(); return; }
  const [a, m, d] = data.value.split('-');
  confirmacao.textContent = `Simulação: ${nome.value.trim()}, ${d}/${m}/${a} às ${hora.value}. Nada foi reservado nem enviado.`;
});
