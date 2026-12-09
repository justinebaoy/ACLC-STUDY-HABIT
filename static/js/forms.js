(function () {
  document.addEventListener("submit", function (event) {
    var form = event.target;
    if (!form || form.tagName !== "FORM") return;

    if (form.dataset.submitting === "true") {
      event.preventDefault();
      return;
    }

    if (typeof form.checkValidity === "function" && !form.checkValidity()) return;

    var button = form.querySelector('button[type="submit"], input[type="submit"]');
    if (!button) return;

    form.dataset.submitting = "true";
    form.setAttribute("aria-busy", "true");
    button.disabled = true;

    if (button.tagName === "BUTTON") {
      button.textContent = "Working…";
    } else {
      button.value = "Working…";
    }
  });
})();
