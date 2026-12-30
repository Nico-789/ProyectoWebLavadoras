const formulario = document.getElementById("formulario");
const confirmacion = document.getElementById("confirmacion");
const boton = document.getElementById("enviar");
const general = document.getElementById("error-general");

// Mensajes para los errores de formato de FastAPI, que llegan en inglés.
const MENSAJES = {
  tipo_electrodomestico: "Elige un electrodoméstico",
  tipo_servicio: "Elige el tipo de servicio",
  fecha: "Elige un día",
  hora_inicial: "Elige una hora",
};
const GENERICO = "No pudimos enviar tu solicitud. Revisa tu conexión e inténtalo de nuevo.";
const DEMASIADOS = "Has enviado muchas solicitudes, intenta más tarde";

function hoyEnBogota() {
  return new Intl.DateTimeFormat("en-CA", { timeZone: "America/Bogota" }).format(new Date());
}

function ponerMinimo() {
  formulario.elements.fecha.min = hoyEnBogota();
}

function limpiarErrores() {
  formulario.querySelectorAll(".error").forEach((p) => (p.textContent = ""));
  formulario.querySelectorAll("[aria-invalid]").forEach((c) => c.removeAttribute("aria-invalid"));
}

function mostrarError(campo, mensaje) {
  const control = formulario.elements[campo];
  const destino = control ? document.getElementById("error-" + campo) : general;
  destino.textContent = mensaje;
  if (control) control.setAttribute("aria-invalid", "true");
}

function mostrarErrores(detalle) {
  if (Array.isArray(detalle)) {
    detalle.forEach((e) => {
      const campo = e.loc[e.loc.length - 1];
      mostrarError(campo, MENSAJES[campo] || "Revisa este dato");
    });
  } else if (detalle && detalle.campo) {
    mostrarError(detalle.campo, detalle.mensaje);
  } else {
    general.textContent = typeof detalle === "string" ? detalle : GENERICO;
  }
  const primero = formulario.querySelector('[aria-invalid="true"]');
  if (primero) primero.focus();
}

formulario.addEventListener("submit", async (evento) => {
  evento.preventDefault();
  if (boton.disabled) return;
  limpiarErrores();
  boton.disabled = true;
  boton.textContent = "Enviando…";
  try {
    const respuesta = await fetch("/solicitudes", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        ...Object.fromEntries(new FormData(formulario)),
        // FormData omite la casilla sin marcar; el servidor espera un booleano.
        acepta_datos: formulario.elements.acepta_datos.checked,
      }),
    });
    if (respuesta.ok) {
      formulario.hidden = true;
      confirmacion.hidden = false;
      confirmacion.focus();
    } else if (respuesta.status === 422 || respuesta.status === 400) {
      mostrarErrores((await respuesta.json()).detail);
    } else if (respuesta.status === 429) {
      // No se limpia el formulario: el cliente conserva lo que escribió.
      general.textContent = DEMASIADOS;
    } else {
      general.textContent = GENERICO;
    }
  } catch {
    general.textContent = GENERICO;
  } finally {
    boton.disabled = false;
    boton.textContent = "Enviar solicitud";
  }
});

document.getElementById("otra").addEventListener("click", () => {
  formulario.reset();
  limpiarErrores();
  ponerMinimo();
  confirmacion.hidden = true;
  formulario.hidden = false;
});

ponerMinimo();