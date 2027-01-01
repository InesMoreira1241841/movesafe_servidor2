```javascript
// Garante que todo o código DOM só corre quando o HTML estiver totalmente carregado
document.addEventListener("DOMContentLoaded", function () {

    /* ============================================================
       1. MÓDULO: DASHBOARD (zona, métricas, gráficos e alerta)
       Área privada. O SESSAO_ID vem do privado/home.html
       ============================================================ */

    // Só arranca nas páginas que têm os gráficos
    if (document.getElementById("gTemp")) {
        iniciarDashboard();
    }

    /* ============================================================
       2. MÓDULO: DOENTES (filtro da tabela)
       ============================================================ */

    const filtro = document.getElementById("filtroDoentes");

    if (filtro) {
        filtro.addEventListener("input", function () {
            const termo = this.value.toLowerCase();

            document.querySelectorAll("#tabelaDoentes tbody tr").forEach(function (linha) {
                linha.hidden = !linha.textContent.toLowerCase().includes(termo);
            });
        });
    }

});


function iniciarDashboard() {

    // ---------- Configuração ----------
    const SESSAO_ID = window.SESSAO_ID || 1;
    const ATIVA = window.SESSAO_ATIVA !== false;
    const INTERVALO_MS = 2000;
    const REPETIR_SOM_MS = 10000;
    const INTERVALO_ALERTAS_MS = 10000;

    const COR = {
        temp: '#F59E0B',
        fc: '#E5484D',
        rmssd: '#0E5FD8',
        emg: '#7C5CFC'
    };

    const ZONAS = {
        segura: {
            nome: 'Segura',
            classe: 'estado-ok',
            texto: 'Intensidade adequada, sem sinais críticos.'
        },
        limite: {
            nome: 'Limite',
            classe: 'estado-warn',
            texto: 'Sinais precoces de fadiga. Recomenda-se abrandar.'
        },
        sobrecarga: {
            nome: 'Sobrecarga',
            classe: 'estado-danger',
            texto: 'Exaustão, stresse cardiovascular ou sobreaquecimento. Parar ou abrandar já.'
        }
    };


    // ---------- Gráficos ----------
    function criarGrafico(canvasId, cor) {
        return new Chart(document.getElementById(canvasId), {
            type: 'line',
            data: {
                labels: [],
                datasets: [{
                    data: [],
                    borderColor: cor,
                    backgroundColor: cor + '1A',
                    borderWidth: 2,
                    tension: 0.3,
                    pointRadius: 0,
                    fill: true
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                animation: false,
                plugins: {
                    legend: { display: false }
                },
                scales: {
                    x: {
                        ticks: {
                            maxTicksLimit: 6,
                            color: '#667085'
                        },
                        grid: { display: false }
                    },
                    y: {
                        ticks: { color: '#667085' },
                        grid: { color: '#E4E7EC' }
                    }
                }
            }
        });
    }

    const graficos = {
        temp: criarGrafico('gTemp', COR.temp),
        fc: criarGrafico('gFc', COR.fc),
        rmssd: criarGrafico('gRmssd', COR.rmssd),
        emg: criarGrafico('gEmg', COR.emg)
    };

    function atualizarGrafico(g, labels, valores) {
        g.data.labels = labels;
        g.data.datasets[0].data = valores;
        g.update('none');
    }


    // ---------- Som do alerta ----------
    let audioCtx = null;
    let somAtivo = false;
    let ultimoSom = 0;

    const btnSom = document.getElementById('btnSom');

    btnSom.addEventListener('click', () => {
        audioCtx = audioCtx || new (window.AudioContext || window.webkitAudioContext)();

        somAtivo = !somAtivo;

        btnSom.classList.toggle('ligado', somAtivo);

        btnSom.innerHTML = somAtivo
            ? '<i class="bi bi-volume-up me-1"></i>Som dos alertas ligado'
            : '<i class="bi bi-volume-mute me-1"></i>Ativar som dos alertas';

        if (somAtivo) tocarAlerta();
    });

    function tocarAlerta() {
        if (!somAtivo || !audioCtx) return;

        ultimoSom = Date.now();

        // 3 beeps curtos
        [0, 0.3, 0.6].forEach(atraso => {
            const osc = audioCtx.createOscillator();
            const ganho = audioCtx.createGain();

            osc.type = 'square';
            osc.frequency.value = 880;
            ganho.gain.value = 0.08;

            osc.connect(ganho);
            ganho.connect(audioCtx.destination);

            const inicio = audioCtx.currentTime + atraso;

            osc.start(inicio);
            osc.stop(inicio + 0.18);
        });
    }


    // ---------- Atualização das métricas ----------
    let alertaAnterior = false;

    function mostrarZona(zona) {
        const z = ZONAS[zona];

        const badge = document.getElementById('zonaBadge');
        const cartao = document.getElementById('cartaoZona');

        badge.className = 'badge-estado ' + (z ? z.classe : '');
        cartao.className = 'cartao zona ' + (z ? z.classe : '');

        badge.textContent = z ? z.nome : zona;

        document.getElementById('zonaTexto').textContent = z ? z.texto : '';
    }

    function tratarAlerta(ativo, hora) {
        const caixa = document.getElementById('alertaCaixa');

        caixa.classList.toggle('d-none', !ativo);

        if (ativo) {
            document.getElementById('alertaHora').textContent = 'Último registo às ' + hora;

            if (!alertaAnterior || Date.now() - ultimoSom > REPETIR_SOM_MS) {
                tocarAlerta();
            }
        }

        alertaAnterior = ativo;
    }


    async function atualizar() {
        const estado = document.getElementById('estadoLigacao');

        try {
            const endpoint = ATIVA
                ? '/api/ultimos/' + SESSAO_ID
                : '/api/sessao/' + SESSAO_ID + '/registos';

            const r = await fetch(endpoint);

            if (r.status === 401) {
                window.location.href = '/login';
                return;
            }

            if (!r.ok) {
                throw new Error('Erro ' + r.status);
            }

            const dados = await r.json();

            if (!Array.isArray(dados) || dados.length === 0) {
                estado.textContent = 'Ligado, à espera de dados da sessão ' + SESSAO_ID;
                return;
            }

            const ultimo = dados[dados.length - 1];
            const horas = dados.map(d => d.timestamp.slice(11, 19));

            // Cartões
            document.getElementById('valTemp').textContent = ultimo.temperatura;
            document.getElementById('valFc').textContent = ultimo.fc;
            document.getElementById('valRmssd').textContent = ultimo.rmssd;
            document.getElementById('valFadiga').textContent = ultimo.fadiga_pct;

            mostrarZona(ultimo.zona);

            // Gráficos
            atualizarGrafico(graficos.temp, horas, dados.map(d => d.temperatura));
            atualizarGrafico(graficos.fc, horas, dados.map(d => d.fc));
            atualizarGrafico(graficos.rmssd, horas, dados.map(d => d.rmssd));
            atualizarGrafico(graficos.emg, horas, dados.map(d => d.emg_rms));

            // Alerta atual
            tratarAlerta(
                ATIVA && ultimo.alerta_ativo === true,
                horas[horas.length - 1]
            );

            estado.textContent = (ATIVA ? 'Atualizado às ' : 'Sessão terminada · dados até às ')
                + horas[horas.length - 1] + ' · sessão ' + SESSAO_ID;

        } catch (e) {
            estado.textContent = 'Sem ligação ao servidor. A tentar de novo…';
        }
    }


    // ---------- Histórico de eventos de alerta ----------
    async function atualizarAlertas() {

        const estado = document.getElementById('estadoAlertas');
        const lista = document.getElementById('listaAlertas');

        try {
            const resposta = await fetch('/api/sessao/' + SESSAO_ID + '/alertas');

            if (resposta.status === 401) {
                window.location.href = '/login';
                return;
            }

            if (!resposta.ok) {
                throw new Error('Erro ' + resposta.status);
            }

            const alertas = await resposta.json();

            lista.replaceChildren();

            if (!Array.isArray(alertas) || alertas.length === 0) {

                const linha = document.createElement('tr');
                const celula = document.createElement('td');

                celula.colSpan = 3;
                celula.className = 'text-center legenda py-3';
                celula.textContent = 'Não existem eventos de alerta nesta sessão.';

                linha.appendChild(celula);
                lista.appendChild(linha);

            } else {

                alertas.forEach(alerta => {

                    const linha = document.createElement('tr');

                    const data = document.createElement('td');
                    data.textContent = alerta.timestamp || '–';

                    const tipo = document.createElement('td');
                    tipo.textContent = alerta.tipo || '–';

                    const mensagem = document.createElement('td');
                    mensagem.textContent = alerta.mensagem || '–';

                    linha.append(data, tipo, mensagem);

                    lista.appendChild(linha);
                });
            }

            estado.textContent = alertas.length +
                (alertas.length === 1 ? ' evento' : ' eventos');

        } catch (erro) {
            estado.textContent = 'Não foi possível carregar os alertas.';
        }
    }


    // ---------- Arranque ----------
    atualizar();
    atualizarAlertas();

    if (ATIVA) {
        setInterval(atualizar, INTERVALO_MS);
        setInterval(atualizarAlertas, INTERVALO_ALERTAS_MS);
    }
}
```