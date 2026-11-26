/* Shared behaviour for forms and buttons marked with data-api. */
(function () {
  "use strict";

  async function callApi(url, method, body) {
    const options = {
      method: method,
      headers: { "Content-Type": "application/json" },
      credentials: "same-origin",
    };
    if (body !== undefined) {
      options.body = JSON.stringify(body);
    }
    const response = await fetch(url, options);
    let data = {};
    try {
      data = await response.json();
    } catch (_err) {
      data = { error: "Something went wrong. Please try again.", field: null };
    }
    return { ok: response.ok, status: response.status, data: data };
  }

  function clearErrors(form) {
    form.querySelectorAll("[data-error-for]").forEach((el) => (el.textContent = ""));
    const formError = form.querySelector("[data-form-error]");
    if (formError) formError.textContent = "";
  }

  function showError(form, data) {
    const message = data.error || "Something went wrong. Please try again.";
    const fieldEl = data.field && form.querySelector(`[data-error-for="${data.field}"]`);
    if (fieldEl) {
      fieldEl.textContent = message;
      return;
    }
    const formError = form.querySelector("[data-form-error]");
    if (formError) formError.textContent = message;
  }

  function formToBody(form) {
    const body = {};
    new FormData(form).forEach((value, key) => {
      body[key] = value;
    });
    return body;
  }

  function finish(redirect) {
    if (redirect) {
      window.location.assign(redirect);
    } else {
      document.dispatchEvent(new CustomEvent("app:changed"));
    }
  }

  document.addEventListener("submit", async (event) => {
    const form = event.target.closest("form[data-api]");
    if (!form) return;
    event.preventDefault();
    clearErrors(form);
    const method = form.dataset.method || "POST";
    const result = await callApi(form.dataset.api, method, formToBody(form));
    if (result.ok) {
      form.reset();
      finish(form.dataset.redirect);
    } else {
      showError(form, result.data);
    }
  });

  document.addEventListener("click", async (event) => {
    const button = event.target.closest("button[data-api]");
    if (!button || button.closest("form")) return;
    event.preventDefault();
    const method = button.dataset.method || "POST";
    const result = await callApi(button.dataset.api, method, {});
    if (result.ok) {
      finish(button.dataset.redirect);
    } else {
      window.alert(result.data.error || "Something went wrong. Please try again.");
    }
  });
})();
