(function () {
  const form = document.querySelector(".mood-form");
  const btn = document.getElementById("submit-btn");
  if (!form || !btn) return;

  form.addEventListener("submit", function () {
    if (!form.checkValidity()) return;

    btn.disabled = true;
    btn.classList.add("loading");
    btn.setAttribute("aria-busy", "true");

    const text = btn.querySelector(".btn-text");
    const loading = btn.querySelector(".btn-loading");
    if (text) text.hidden = true;
    if (loading) loading.hidden = false;
  });
})();
