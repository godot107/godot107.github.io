/* site-chat widget (beta). Plain JS, no dependencies, no inline handlers.
 * Load with: <script defer src="/assets/js/site-chat.js" data-api="https://<api-id>.execute-api.us-east-1.amazonaws.com"></script>
 * Text is always inserted with textContent; only willieman.com and github.com/godot107 URLs become links.
 */
(function () {
  "use strict";
  var me = document.currentScript;
  var API = me && me.getAttribute("data-api");
  if (!API) return;
  API = API.replace(/\/$/, "");
  var RESUME = (me.getAttribute("data-resume") || "/assets/pdf/Willie_Man_cv.pdf");
  // Cloudflare Turnstile site key (optional). Loaded only when the fit or contact form opens.
  var SITEKEY = me.getAttribute("data-turnstile") || "";
  var tsLoad = null, tsIds = {}, tsTok = {};
  function turnstile() {
    if (!SITEKEY) return Promise.resolve(null);
    if (!tsLoad) {
      tsLoad = new Promise(function (ok, fail) {
        window.scTurnstileReady = function () { ok(window.turnstile); };
        var sc = document.createElement("script");
        sc.src = "https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit&onload=scTurnstileReady";
        sc.async = true;
        sc.onerror = function () { tsLoad = null; fail(new Error("turnstile")); };
        document.head.appendChild(sc);
      });
    }
    return tsLoad;
  }
  function check(which, box) {  // render the check once per form; the token arrives by callback
    turnstile().then(function (t) {
      if (!t || tsIds[which] !== undefined) return;
      tsIds[which] = t.render(box, {
        sitekey: SITEKEY, size: "flexible", appearance: "interaction-only", action: which,
        callback: function (tok) { tsTok[which] = tok; },
        "expired-callback": function () { tsTok[which] = ""; },
        "error-callback": function () { tsTok[which] = ""; }
      });
    }).catch(function () { /* blocked or offline: the server answers with a clear message */ });
  }
  function token(which) {
    var t = tsTok[which] || "";
    tsTok[which] = "";  // single use: get a fresh one for the next submit
    if (window.turnstile && tsIds[which] !== undefined) window.turnstile.reset(tsIds[which]);
    return t;
  }
  function waiting(which) { return Boolean(SITEKEY) && !tsTok[which]; }
  var KEY = "siteChatSession", LOGKEY = "siteChatLog", OPENKEY = "siteChatOpen", KEEP = 40;
  // The transcript is kept in this tab only (sessionStorage) so it survives clicking through the site.
  // It is for display: the server keeps its own history and the browser never sends past turns.
  function get(k) { try { return sessionStorage.getItem(k); } catch (e) { return null; } }
  function put(k, v) { try { if (v === null) sessionStorage.removeItem(k); else sessionStorage.setItem(k, v); } catch (e) { /* storage off */ } }
  function saved() { try { return JSON.parse(get(LOGKEY) || "[]"); } catch (e) { return []; } }
  var LINK = /https:\/\/(?:www\.)?(?:willieman\.com|github\.com\/godot107)(?:\/[^\s)<>"']*)?/g;

  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text) e.textContent = text;
    return e;
  }

  function addText(node, text) {
    var last = 0, m;
    LINK.lastIndex = 0;
    while ((m = LINK.exec(text))) {
      var url = m[0].replace(/[.,;:!?]+$/, "");
      node.appendChild(document.createTextNode(text.slice(last, m.index)));
      var a = el("a", null, url);
      a.href = url;
      a.rel = "noopener";
      node.appendChild(a);
      last = m.index + url.length;
    }
    node.appendChild(document.createTextNode(text.slice(last)));
  }

  var btn = el("button", "sc-open", "Ask about my work");
  btn.type = "button";
  btn.setAttribute("aria-expanded", "false");
  btn.appendChild(el("span", "sc-badge", "beta"));

  var panel = el("section", "sc-panel");
  panel.setAttribute("aria-label", "Site assistant (beta)");
  panel.hidden = true;
  var head = el("div", "sc-head");
  head.appendChild(el("strong", null, "Site assistant"));
  head.appendChild(el("span", "sc-badge", "beta"));
  var fresh = el("button", "sc-new", "New chat");
  fresh.type = "button";
  head.appendChild(fresh);
  var forget = el("button", "sc-new", "Delete chat");
  forget.type = "button";
  forget.title = "Delete this conversation from Willie's server now";
  head.appendChild(forget);
  var close = el("button", "sc-close", "×");
  close.type = "button";
  close.setAttribute("aria-label", "Close");
  head.appendChild(close);
  var log = el("div", "sc-log");
  log.setAttribute("aria-live", "polite");
  var note = el("p", "sc-note",
    "An AI assistant that answers from this site's posts and resume. It can be wrong, so check the linked page. " +
    "Chats are deleted after 7 days and aren't tied to who you are. Keep personal details out of the chat (use Contact Willie instead).");
  var privacy = el("a", null, "How chats are handled");
  privacy.href = "/privacy/";
  note.appendChild(document.createTextNode(" "));
  note.appendChild(privacy);
  note.appendChild(document.createTextNode("."));
  // Quick actions: check a job's fit, contact Willie, open the resume.
  var tools = el("div", "sc-tools");
  var fitBtn = el("button", "sc-tool", "Check fit with a job");
  fitBtn.type = "button";
  var contactBtn = el("button", "sc-tool", "Contact Willie");
  contactBtn.type = "button";
  var cv = el("a", "sc-tool", "Resume (PDF)");
  cv.href = RESUME;
  cv.target = "_blank";
  cv.rel = "noopener";
  tools.appendChild(fitBtn);
  tools.appendChild(contactBtn);
  tools.appendChild(cv);

  // Fit check: paste a job description; the reply maps each requirement to his work or a gap.
  var fitForm = el("form", "sc-sub");
  fitForm.hidden = true;
  fitForm.appendChild(el("label", "sc-label", "Paste the job description. You'll get each key requirement matched to Willie's work on this site, or marked as not shown."));
  var jd = el("textarea", "sc-area");
  jd.maxLength = 6000;
  jd.rows = 6;
  jd.setAttribute("aria-label", "Job description");
  fitForm.appendChild(jd);
  var fitCheck = el("div", "sc-check");
  fitForm.appendChild(fitCheck);
  var fitRow = el("div", "sc-row");
  var fitGo = el("button", "sc-send", "Check fit");
  fitGo.type = "submit";
  var fitCancel = el("button", "sc-cancel", "Cancel");
  fitCancel.type = "button";
  fitRow.appendChild(fitGo);
  fitRow.appendChild(fitCancel);
  fitForm.appendChild(fitRow);

  // Contact: goes straight to Willie by email (the model never sees it).
  var cForm = el("form", "sc-sub");
  cForm.hidden = true;
  function field(name, label, type, required, max) {
    var l = el("label", "sc-label", label + (required ? " *" : ""));
    var i = el(type === "textarea" ? "textarea" : "input", type === "textarea" ? "sc-area" : "sc-input");
    if (type !== "textarea") i.type = type;
    else i.rows = 3;
    i.name = name;
    i.maxLength = max;
    i.required = required;
    l.appendChild(i);
    cForm.appendChild(l);
    return i;
  }
  var fName = field("name", "Name", "text", true, 100);
  var fEmail = field("email", "Email", "email", true, 200);
  var fCompany = field("company", "Company", "text", false, 120);
  var fRole = field("role", "Role", "text", false, 120);
  var fNote = field("note", "Message", "textarea", false, 1000);
  // Honeypot: hidden from people and screen readers; bots that fill every field get ignored.
  var trap = el("input", "sc-trap");
  trap.type = "text";
  trap.name = "website";
  trap.tabIndex = -1;
  trap.autocomplete = "off";
  trap.setAttribute("aria-hidden", "true");
  cForm.appendChild(trap);
  var consentL = el("label", "sc-consent");
  var consent = el("input");
  consent.type = "checkbox";
  consent.required = true;
  consentL.appendChild(consent);
  consentL.appendChild(document.createTextNode(
    " Willie may use these details to reply to me. They are emailed to him and kept for 180 days, nothing else."));
  cForm.appendChild(consentL);
  var cCheck = el("div", "sc-check");
  cForm.appendChild(cCheck);
  var cRow = el("div", "sc-row");
  var cGo = el("button", "sc-send", "Send to Willie");
  cGo.type = "submit";
  var cCancel = el("button", "sc-cancel", "Cancel");
  cCancel.type = "button";
  cRow.appendChild(cGo);
  cRow.appendChild(cCancel);
  cForm.appendChild(cRow);

  var form = el("form", "sc-form");
  var input = el("input", "sc-input");
  input.type = "text";
  input.maxLength = 600;
  input.placeholder = "e.g. What has Willie built with AWS?";
  input.setAttribute("aria-label", "Your question");
  var send = el("button", "sc-send", "Send");
  send.type = "submit";
  form.appendChild(input);
  form.appendChild(send);
  panel.appendChild(head);
  panel.appendChild(note);
  panel.appendChild(log);
  panel.appendChild(tools);
  panel.appendChild(fitForm);
  panel.appendChild(cForm);
  panel.appendChild(form);

  function addCards(list) {
    (list || []).slice(0, 3).forEach(function (c) {
      var url = String(c.url || "");
      if (!/^https:\/\/(?:www\.)?willieman\.com\//.test(url)) return;
      var a = el("a", "sc-card");
      a.href = url;
      a.rel = "noopener";
      a.appendChild(el("span", "sc-card-kind", String(c.kind || "")));
      a.appendChild(el("strong", null, String(c.title || url)));
      if (c.summary) a.appendChild(el("span", "sc-card-sum", String(c.summary)));
      log.appendChild(a);
    });
    log.scrollTop = log.scrollHeight;
  }

  function say(who, text, keep, cards) {
    var p = el("p", "sc-msg sc-" + who);
    addText(p, text);
    log.appendChild(p);
    if (cards && cards.length) addCards(cards);
    log.scrollTop = log.scrollHeight;
    if (keep) {
      var l = saved();
      l.push(cards && cards.length ? { w: who, t: text, c: cards } : { w: who, t: text });
      put(LOGKEY, JSON.stringify(l.slice(-KEEP)));
    }
    return p;
  }

  var UNAVAILABLE = "The assistant is temporarily unavailable. Please browse the blog or projects pages " +
    "in the meantime, or try again later.";

  function setAvailable(ok, text) {
    input.disabled = !ok;
    send.disabled = !ok;
    fitBtn.disabled = !ok;
    input.placeholder = ok ? "e.g. What has Willie built with AWS?" : "Temporarily unavailable";
    if (!ok) say("bot sc-off", text || UNAVAILABLE);
  }

  var checked = false;
  function toggle(open) {
    panel.hidden = !open;
    btn.setAttribute("aria-expanded", String(open));
    put(OPENKEY, open ? "1" : null);
    if (open) {
      if (!log.childNodes.length) say("bot", "Hi! Ask me about Willie's projects, blog posts or experience.");
      if (!checked) {
        checked = true;
        fetch(API + "/health")
          .then(function (r) { return r.json(); })
          .then(function (b) { if (b.available === false) setAvailable(false); })
          .catch(function () { /* the first message will report any problem */ });
      }
      if (!input.disabled && !restoring) input.focus();
    }
  }

  btn.addEventListener("click", function () { toggle(panel.hidden); });
  close.addEventListener("click", function () { toggle(false); btn.focus(); });
  function restart(msg) {
    put(KEY, null);
    put(LOGKEY, null);
    while (log.firstChild) log.removeChild(log.firstChild);
    say("bot", msg || "Hi! Ask me about Willie's projects, blog posts or experience.");
    if (!input.disabled) input.focus();
  }
  fresh.addEventListener("click", function () { restart(); });
  // Delete chat: ask the server to delete this conversation, then ask again. The second answer
  // ("0 left") is the visitor's own check, not a promise.
  function forgetOnce(sid) {
    return fetch(API + "/forget", {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify({ session: sid })
    }).then(function (r) {
      return r.json().catch(function () { return {}; }).then(function (b) {
        if (!r.ok || typeof b.deleted !== "number") throw new Error(b.error || "failed");
        return b.deleted;
      });
    });
  }
  forget.addEventListener("click", function () {
    var sid = get(KEY);
    if (!sid) { restart("Nothing from this chat was saved, so there's nothing to delete."); return; }
    if (!window.confirm("Delete this conversation from Willie's server now? This can't be undone.")) return;
    forget.disabled = true;
    var gone = 0;
    forgetOnce(sid)
      .then(function (n) { gone = n; return forgetOnce(sid); })
      .then(function (left) {
        restart(left === 0
          ? "Deleted " + gone + " saved message" + (gone === 1 ? "" : "s") + " from Willie's server. " +
            "I checked again and nothing from that chat is left."
          : "Deleted, but the check still found " + left + " item(s). Please email contact@willieman.com.");
      })
      .catch(function () {
        say("bot", "Sorry, I couldn't delete the chat right now. Please try again, or email contact@willieman.com.");
      })
      .then(function () { forget.disabled = false; });
  });
  document.addEventListener("keydown", function (e) { if (e.key === "Escape" && !panel.hidden) toggle(false); });

  function mode(which) {  // "chat" | "fit" | "contact"
    fitForm.hidden = which !== "fit";
    cForm.hidden = which !== "contact";
    form.hidden = which !== "chat";
    tools.hidden = which !== "chat";
    if (which === "fit") { check("fit", fitCheck); jd.focus(); }
    else if (which === "contact") { check("contact", cCheck); fName.focus(); }
    else if (!input.disabled) input.focus();
  }

  function ask(path, payload, shown) {
    say("me", shown, true);
    send.disabled = true;
    var wait = say("bot sc-wait", "…");
    payload.session = get(KEY) || "";
    return fetch(API + path, {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify(payload)
    })
      .then(function (r) { return r.json().catch(function () { return {}; }); })
      .then(function (b) {
        if (b.session) put(KEY, b.session);
        wait.remove();
        if (b.paused) { setAvailable(false, b.reply); return b; }
        say("bot", b.reply || b.error || "Sorry, something went wrong.", Boolean(b.reply), b.cards);
        send.disabled = false;
        return b;
      })
      .catch(function () {
        wait.remove();
        say("bot", "Sorry, I couldn't reach the assistant. Please try later.");
        send.disabled = false;
        return {};
      });
  }

  form.addEventListener("submit", function (e) {
    e.preventDefault();
    var q = input.value.trim();
    if (!q || send.disabled) return;
    input.value = "";
    ask("/chat", { message: q }, q).then(function () { if (!input.disabled) input.focus(); });
  });

  fitBtn.addEventListener("click", function () { mode("fit"); });
  contactBtn.addEventListener("click", function () { mode("contact"); });
  fitCancel.addEventListener("click", function () { mode("chat"); });
  cCancel.addEventListener("click", function () { mode("chat"); });

  fitForm.addEventListener("submit", function (e) {
    e.preventDefault();
    var t = jd.value.trim();
    if (t.length < 40) { jd.setCustomValidity("Please paste the full job description."); jd.reportValidity(); return; }
    jd.setCustomValidity("");
    if (waiting("fit")) { say("bot", "One moment: a quick bot check is still running. Please press Check fit again in a few seconds."); return; }
    fitGo.disabled = true;
    mode("chat");
    var first = t.split("\n")[0].slice(0, 80);
    ask("/fit", { jd: t, captcha: token("fit") }, "Check my fit for: " + first + (t.length > first.length ? " …" : ""))
      .then(function (b) { fitGo.disabled = false; if (b && b.reply && !b.paused) jd.value = ""; });
  });

  cForm.addEventListener("submit", function (e) {
    e.preventDefault();
    if (!cForm.reportValidity()) return;
    if (waiting("contact")) { say("bot", "One moment: a quick bot check is still running. Please press Send again in a few seconds."); return; }
    cGo.disabled = true;
    var payload = { name: fName.value.trim(), email: fEmail.value.trim(), company: fCompany.value.trim(),
      role: fRole.value.trim(), note: fNote.value.trim(), consent: consent.checked, website: trap.value,
      captcha: token("contact") };
    mode("chat");
    ask("/contact", payload, "Sending my details to Willie…").then(function (b) {
      cGo.disabled = false;
      if (b && b.ok) { cForm.reset(); } else { mode("contact"); }
    });
  });

  document.body.appendChild(btn);
  document.body.appendChild(panel);

  // Carry the chat over from the previous page in this tab: same transcript, panel open if it was.
  var restoring = true;
  saved().forEach(function (m) {
    if (m && (m.w === "me" || m.w === "bot")) say(m.w, String(m.t), false, Array.isArray(m.c) ? m.c : null);
  });
  if (get(OPENKEY) === "1") toggle(true);
  restoring = false;

  // Any link to "#contact" (e.g. "source code on request" in a post) opens the panel on the contact form.
  function openContact() { toggle(true); mode("contact"); }
  document.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest('a[href="#contact"]');
    if (a) { e.preventDefault(); openContact(); }
  });
  if (location.hash === "#contact") openContact();
})();
