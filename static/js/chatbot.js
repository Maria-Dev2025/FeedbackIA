document.addEventListener("DOMContentLoaded", () => {
  const grupos = document.querySelectorAll(".options[data-group]");
  const blocoMensagem = document.getElementById("bloco-mensagem");
  const btnEnviar = document.getElementById("btn-enviar");
  const campoMensagem = document.getElementById("mensagem");
  const contador = document.getElementById("char-counter");
  const LIMITE_MAX = 500;
  const LIMITE_MIN = 10;

  const respostas = {
    bem_atendido: null,
    problema_resolvido: null,
    nota: null,
  };

  grupos.forEach((grupo) => {
    const nomeGrupo = grupo.dataset.group;
    const botoes = grupo.querySelectorAll(".option-btn");

    botoes.forEach((botao) => {
      botao.addEventListener("click", () => {
        // Remove seleção anterior dentro do mesmo grupo
        botoes.forEach((b) => b.classList.remove("selected"));
        botao.classList.add("selected");

        const valor = botao.dataset.value;
        respostas[nomeGrupo] = valor;
        document.getElementById(nomeGrupo).value = valor;

        avaliarExibicaoDoTexto();
        avaliarBotaoEnviar();
      });
    });
  });

  campoMensagem.addEventListener("input", () => {
    atualizarContador();
    avaliarBotaoEnviar();
  });

  function atualizarContador() {
    const tamanho = campoMensagem.value.length;
    contador.textContent = `${tamanho}/${LIMITE_MAX} caracteres`;
    contador.classList.toggle("warning", tamanho > LIMITE_MAX - 50);
  }

  function avaliarExibicaoDoTexto() {
    const precisaDeTexto =
      respostas.bem_atendido === "nao" ||
      respostas.problema_resolvido === "nao" ||
      (respostas.nota && parseInt(respostas.nota) <= 3);

    if (precisaDeTexto) {
      blocoMensagem.classList.remove("hidden");
    } else {
      blocoMensagem.classList.add("hidden");
      campoMensagem.value = "";
      atualizarContador();
    }
  }

  function avaliarBotaoEnviar() {
    const todasRespondidas =
      respostas.bem_atendido !== null &&
      respostas.problema_resolvido !== null &&
      respostas.nota !== null;

    const precisaDeTexto = !blocoMensagem.classList.contains("hidden");
    const textoValido = !precisaDeTexto || campoMensagem.value.trim().length >= LIMITE_MIN;

    btnEnviar.disabled = !(todasRespondidas && textoValido);
  }
});
