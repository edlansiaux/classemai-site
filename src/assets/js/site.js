/* ClassemAI site behaviour: mobile navigation and contact form. No tracking, no cookies. */
(function () {
  "use strict";

  // ---- Mobile navigation ----
  var toggle = document.querySelector(".nav-toggle");
  var nav = document.getElementById("site-nav");
  if (toggle && nav) {
    toggle.addEventListener("click", function () {
      var open = nav.classList.toggle("is-open");
      toggle.setAttribute("aria-expanded", String(open));
    });
    document.addEventListener("keydown", function (ev) {
      if (ev.key === "Escape" && nav.classList.contains("is-open")) {
        nav.classList.remove("is-open");
        toggle.setAttribute("aria-expanded", "false");
        toggle.focus();
      }
    });
  }

  // ---- Contact form ----
  var form = document.getElementById("form");
  if (!form) return;
  var status = form.querySelector(".form-status");
  var loadedAt = Date.now();
  var d = form.dataset;

  // Preselect the reason from ?reason=demo
  var reason = new URLSearchParams(location.search).get("reason");
  var select = form.elements.reason;
  if (reason && select && select.querySelector('option[value="' + reason.replace(/[^a-z]/g, "") + '"]')) {
    select.value = reason;
  }

  function setError(field, message) {
    var box = field.closest(".field");
    var old = box.querySelector(".field-error");
    if (old) old.remove();
    if (!message) {
      field.removeAttribute("aria-invalid");
      field.removeAttribute("aria-describedby");
      return;
    }
    var p = document.createElement("p");
    p.className = "field-error";
    p.id = field.id + "-error";
    p.textContent = message;
    box.appendChild(p);
    field.setAttribute("aria-invalid", "true");
    field.setAttribute("aria-describedby", p.id);
  }

  function validate() {
    var first = null;
    Array.prototype.forEach.call(form.querySelectorAll("[required]"), function (field) {
      var message = "";
      if (field.type === "checkbox") {
        if (!field.checked) message = d.errConsent;
      } else if (!field.value.trim()) {
        message = d.errRequired;
      } else if (field.type === "email" && !/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(field.value.trim())) {
        message = d.errEmail;
      }
      setError(field, message);
      if (message && !first) first = field;
    });
    if (first) first.focus();
    return !first;
  }

  function say(text, kind, withEmail) {
    status.className = "form-status " + (kind ? "is-" + kind : "");
    status.textContent = text + (withEmail ? " " + d.email + "." : "");
  }

  form.addEventListener("submit", function (ev) {
    ev.preventDefault();
    if (!validate()) return;

    // Spam traps: hidden field filled, or submitted faster than a person can type.
    if (form.elements.website.value || Date.now() - loadedAt < 3000) {
      say(d.ok, "ok");
      form.reset();
      return;
    }

    var data = {
      name: form.elements.name.value.trim(),
      email: form.elements.email.value.trim(),
      organisation: form.elements.organisation.value.trim(),
      role: form.elements.role.value.trim(),
      reason: select.options[select.selectedIndex].text,
      message: form.elements.message.value.trim(),
      page: location.href
    };

    if (!d.endpoint) {
      var body = [
        data.message, "",
        data.name + (data.role ? ", " + data.role : ""),
        data.organisation,
        data.email
      ].join("\n");
      location.href = "mailto:" + d.email +
        "?subject=" + encodeURIComponent("[ClassemAI] " + data.reason + " - " + data.organisation) +
        "&body=" + encodeURIComponent(body);
      say(d.mailto, "ok", true);
      return;
    }

    var button = form.querySelector("button[type=submit]");
    button.disabled = true;
    fetch(d.endpoint, {
      method: "POST",
      headers: { "Content-Type": "application/json", "Accept": "application/json" },
      body: JSON.stringify(data)
    }).then(function (res) {
      if (!res.ok) throw new Error(String(res.status));
      form.reset();
      say(d.ok, "ok");
    }).catch(function () {
      say(d.fail, "error", true);
    }).then(function () {
      button.disabled = false;
    });
  });
})();
