// Garante que todo o código DOM só corre quando o HTML estiver totalmente carregado
document.addEventListener("DOMContentLoaded", function () {

    if (document.getElementById("gTemp")) {
        iniciarDashboard();
    }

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

    const SESSAO_ID = window.SESSAO_ID || 1;
    const ATIVA = window.SESSAO_ATIVA !== false;
    const INTERVALO_MS = 2000;
    const REPETIR_SOM_MS = 10000;
    const INTERVALO_ALERTAS_MS = 10000;
    const LIMITE_PAGINA = 5000;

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

    // Criação dos gráficos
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

    // Som dos alertas
    let audioCtx = null;
    let somAtivo = false;
    let ultimoSom = 0;

    const btnSom = document.getElementById('btnSom');

    if (!ATIVA) {
        btnSom.disabled = true;
        btnSom.innerHTML = '<i class="bi bi-volume-mute me-1"></i>Som indisponível · sessão terminada';
        btnSom.title = 'Os alertas sonoros só estão disponíveis durante sessões ativas.';
    }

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
        // Impede o som em sessões terminadas ou quando o som não está ativo
        if (!ATIVA || !somAtivo || !audioCtx) return;

        ultimoSom = Date.now();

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

    // Apresentação da zona de esforço
    function mostrarZona(zona) {
        const z = ZONAS[zona];
        const badge = document.getElementById('zonaBadge');
        const cartao = document.getElementById('cartaoZona');

        badge.className = 'badge-estado ' + (z ? z.classe : '');
        cartao.className = 'cartao zona ' + (z ? z.classe : '');

        badge.textContent = z ? z.nome : zona;
        document.getElementById('zonaTexto').textContent = z ? z.texto : '';
    }

    let alertaAnterior = false;

    function tratarAlerta(ativo, hora) {
        const caixa = document.getElementById('alertaCaixa');
        const titulo = document.getElementById('alertaTitulo');

        caixa.classList.toggle('d-none', !ativo);

        if (ativo) {
            titulo.textContent = ATIVA
                ? 'Alerta: doente em zona de sobrecarga'
                : 'Último registo da sessão: zona de sobrecarga';

            document.getElementById('alertaHora').textContent =
                'Último registo às ' + hora;

            if (ATIVA && (!alertaAnterior || Date.now() - ultimoSom > REPETIR_SOM_MS)) {
                tocarAlerta();
            }
        }

        alertaAnterior = ativo;
    }

    // Carrega todos os registos de uma sessão terminada, por páginas
    async function carregarTodosRegistos() {
        let todosRegistos = [];
        let antesId = null;

        while (true) {
            let endpoint = '/api/sessao/' + SESSAO_ID
                + '/registos?limit=' + LIMITE_PAGINA;

            if (antesId !== null) {
                endpoint += '&before_id=' + encodeURIComponent(antesId);
            }

            const resposta = await fetch(endpoint);

            if (resposta.status === 401) {
                window.location.href = '/login';
                return null;
            }

            if (!resposta.ok) {
                throw new Error('Erro ao carregar registos: ' + resposta.status);
            }

            const pagina = await resposta.json();

            if (!Array.isArray(pagina)) {
                throw new Error('Resposta inválida ao carregar registos.');
            }

            if (pagina.length === 0) {
                break;
            }

            // Coloca os registos mais antigos antes dos mais recentes
            todosRegistos = pagina.concat(todosRegistos);

            if (pagina.length < LIMITE_PAGINA) {
                break;
            }

            const novoAntesId = pagina[0].id;

            if (!Number.isInteger(novoAntesId) || novoAntesId <= 0) {
                throw new Error('ID de registo inválido na paginação.');
            }

            if (antesId !== null && novoAntesId >= antesId) {
                throw new Error('Não foi possível avançar na paginação.');
            }

            antesId = novoAntesId;
        }

        return todosRegistos;
    }

    // Atualização da dashboard
    async function atualizar() {
        const estado = document.getElementById('estadoLigacao');

        try {
            let dados;

            if (ATIVA) {
                const resposta = await fetch('/api/ultimos/' + SESSAO_ID);

                if (resposta.status === 401) {
                    window.location.href = '/login';
                    return;
                }

                if (!resposta.ok) {
                    throw new Error('Erro ' + resposta.status);
                }

                dados = await resposta.json();

            } else {
                dados = await carregarTodosRegistos();

                if (dados === null) return;
            }

            if (!Array.isArray(dados) || dados.length === 0) {
                estado.textContent = ATIVA
                    ? 'Ligado, à espera de dados da sessão ' + SESSAO_ID
                    : 'Sessão terminada · sem registos de telemetria';
                return;
            }

            const ultimo = dados[dados.length - 1];
            const horas = dados.map(d => d.timestamp.slice(11, 19));

            document.getElementById('valTemp').textContent = ultimo.temperatura;
            document.getElementById('valFc').textContent = ultimo.fc;
            document.getElementById('valRmssd').textContent = ultimo.rmssd;
            document.getElementById('valFadiga').textContent = ultimo.fadiga_pct;

            mostrarZona(ultimo.zona);

            atualizarGrafico(graficos.temp, horas, dados.map(d => d.temperatura));
            atualizarGrafico(graficos.fc, horas, dados.map(d => d.fc));
            atualizarGrafico(graficos.rmssd, horas, dados.map(d => d.rmssd));
            atualizarGrafico(graficos.emg, horas, dados.map(d => d.emg_rms));

            tratarAlerta(
                ultimo.alerta_ativo === true,
                horas[horas.length - 1]
            );

            estado.textContent = (ATIVA ? 'Atualizado às ' : 'Sessão terminada · dados até às ')
                + horas[horas.length - 1] + ' · sessão ' + SESSAO_ID;

        } catch (e) {
            console.error('Erro na atualização da dashboard:', e);
            estado.textContent = 'Sem ligação ao servidor. A tentar de novo…';
        }
    }

    // Histórico de eventos de alerta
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
            console.error('Erro ao carregar eventos de alerta:', erro);
            estado.textContent = 'Não foi possível carregar os alertas.';
        }
    }

    // Arranque da dashboard
    atualizar();
    atualizarAlertas();

    if (ATIVA) {
        setInterval(atualizar, INTERVALO_MS);
        setInterval(atualizarAlertas, INTERVALO_ALERTAS_MS);
    }
}