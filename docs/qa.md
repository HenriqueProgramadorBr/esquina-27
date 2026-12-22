# QA: Esquina 27

22/12/2026, Chromium (Playwright): `python3 tools/qa.py axe.min.js`

| Teste | Resultado |
|---|---|
| 320px sem rolagem horizontal | passou  |
| 320px sem erros de console ou rede | passou  |
| 360px sem rolagem horizontal | passou  |
| 360px sem erros de console ou rede | passou  |
| 768px sem rolagem horizontal | passou  |
| 768px sem erros de console ou rede | passou  |
| 1280px sem rolagem horizontal | passou  |
| 1280px sem erros de console ou rede | passou  |
| 1440px sem rolagem horizontal | passou  |
| 1440px sem erros de console ou rede | passou  |
| âncoras internas existem | passou  |
| um único h1 | passou  |
| primeiro Tab foca o link de salto | passou  |
| uma linha de horário destacada como hoje | passou  |
| soma dos serviços | passou  |
| seta rola a galeria | passou  |
| axe-core sem violações (1280px) | passou  |
| diálogo abre com os serviços | passou  |
| axe-core sem violações (diálogo) | passou  |
| vazio mostra 3 erros | passou  |
| foco no primeiro erro | passou  |
| segunda-feira é recusada | passou  |
| data passada é recusada | passou  |
| sábado oferece 9h a 17h | passou  |
| simulação avisa que nada foi reservado | passou  |
| Esc fecha o diálogo | passou  |
| menu móvel abre | passou  |
| axe-core sem violações (menu móvel) | passou  |
| Esc fecha o menu e devolve o foco | passou  |
| link do menu navega e fecha | passou  |
| barra fixa abre o agendamento | passou  |
| sem JavaScript: menu, serviços e horários visíveis; botões de agendar ocultos | passou  |
| peso total abaixo de 1,5 MB | passou 107 KB |

## Não executado
Firefox, Safari, Edge, aparelho físico, leitor de tela, zoom de 200%, Lighthouse.

O estado aberto/fechado usa o relógio do visitante; não foi testado em vários horários.
