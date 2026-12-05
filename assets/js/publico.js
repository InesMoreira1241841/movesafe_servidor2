// Garante que todo o código DOM só corre quando o HTML estiver totalmente carregado
document.addEventListener("DOMContentLoaded", function () {

    /* ============================================================
       1. MÓDULO: LOGIN (mostrar / ocultar palavra-passe)
       ============================================================ */
    const botaoVer = document.getElementById("verPassword");
    const campoPassword = document.getElementById("password");

    if (botaoVer && campoPassword) {
        botaoVer.addEventListener("click", function () {
            const mostrar = campoPassword.type === "password";
            campoPassword.type = mostrar ? "text" : "password";
            botaoVer.setAttribute("aria-label", mostrar ? "Ocultar palavra-passe" : "Mostrar palavra-passe");
            botaoVer.innerHTML = mostrar ? '<i class="bi bi-eye-slash"></i>' : '<i class="bi bi-eye"></i>';
        });
    }

});
