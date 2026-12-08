/* site-chat widget (beta). Plain JS, no dependencies, no inline handlers.
 * Load with: <script defer src="/assets/js/site-chat.js" data-api="https://<api-id>.execute-api.us-east-1.amazonaws.com"></script>
 * Text is always inserted with textContent; only willieman.com and github.com/godot107 URLs become links.
 */
(function () {
  "use strict";
  var me = document.currentScript;
  var API = me && me.getAttribute("data-api");
  if (!API) return;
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
  var close = el("button", "sc-close", "×");
  close.type = "button";
  close.setAttribute("aria-label", "Close");
  head.appendChild(close);
  var log = el("div", "sc-log");
  log.setAttribute("aria-live", "polite");
  var note = el("p", "sc-note",
    "An AI assistant that answers from this site's posts and resume. It can be wrong, so check the linked page. " +
    "Chats are deleted after 7 days and aren't tied to who you are. Please don't share personal details.");
  var privacy = el("a", null, "How chats are handled");
  privacy.href = "/privacy/";
  note.appendChild(document.createTextNode(" "));
  note.appendChild(privacy);
  note.appendChild(document.createTextNode("."));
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
  panel.appendChild(form);

  function say(who, text, keep) {
    var p = el("p", "sc-msg sc-" + who);
    addText(p, text);
    log.appendChild(p);
    log.scrollTop = log.scrollHeight;
    if (keep) {
      var l = saved();
      l.push({ w: who, t: text });
      put(LOGKEY, JSON.stringify(l.slice(-KEEP)));
    }
    return p;
  }

  var UNAVAILABLE = "The assistant is temporarily unavailable. Please browse the blog or projects pages " +
    "in the meantime, or try again later.";

  function setAvailable(ok, text) {
    input.disabled = !ok;
    send.disabled = !ok;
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
        fetch(API.replace(/\/$/, "") + "/health")
          .then(function (r) { return r.json(); })
          .then(function (b) { if (b.available === false) setAvailable(false); })
          .catch(function () { /* the first message will report any problem */ });
      }
      if (!input.disabled && !restoring) input.focus();
    }
  }

  btn.addEventListener("click", function () { toggle(panel.hidden); });
  close.addEventListener("click", function () { toggle(false); btn.focus(); });
  fresh.addEventListener("click", function () {
    put(KEY, null);
    put(LOGKEY, null);
    while (log.firstChild) log.removeChild(log.firstChild);
    say("bot", "Hi! Ask me about Willie's projects, blog posts or experience.");
    if (!input.disabled) input.focus();
  });
  document.addEventListener("keydown", function (e) { if (e.key === "Escape" && !panel.hidden) toggle(false); });

  form.addEventListener("submit", function (e) {
    e.preventDefault();
    var q = input.value.trim();
    if (!q || send.disabled) return;
    say("me", q, true);
    input.value = "";
    send.disabled = true;
    var wait = say("bot sc-wait", "…");
    fetch(API.replace(/\/$/, "") + "/chat", {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify({ message: q, session: get(KEY) || "" })
    })
      .then(function (r) { return r.json().catch(function () { return {}; }); })
      .then(function (b) {
        if (b.session) put(KEY, b.session);
        wait.remove();
        if (b.paused) return setAvailable(false, b.reply);
        say("bot", b.reply || b.error || "Sorry, something went wrong.", Boolean(b.reply));
        send.disabled = false;
        input.focus();
      })
      .catch(function () {
        wait.remove();
        say("bot", "Sorry, I couldn't reach the assistant. Please try later.");
        send.disabled = false;
      });
  });

  document.body.appendChild(btn);
  document.body.appendChild(panel);

  // Carry the chat over from the previous page in this tab: same transcript, panel open if it was.
  var restoring = true;
  saved().forEach(function (m) { if (m && (m.w === "me" || m.w === "bot")) say(m.w, String(m.t)); });
  if (get(OPENKEY) === "1") toggle(true);
  restoring = false;
})();
