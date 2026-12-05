"use strict";

const byId = id => document.getElementById(id);
const entry = byId("entry");
const workspace = byId("workspace");
const transcript = byId("transcript");
const scrollArea = byId("conversation");
const questionInput = byId("question");
const welcome = byId("welcome");
const entryOptions = byId("entry-options");
const accountForm = byId("account-form");
const accountDialog = byId("account-dialog");
const confirmDialog = byId("confirm-dialog");
const sidebarToggle = byId("sidebar-toggle");
const stateSelect = byId("state");
const secondaryStateSelect = byId("secondary-state");
stateSelect.value = sessionStorage.getItem("legal-state") || "";
secondaryStateSelect.value = sessionStorage.getItem("legal-secondary-state") || "";
const keyboardComposer = matchMedia("(hover: hover) and (pointer: fine)");
const profileLabels = new Map([
  ["family", "Family law"],
  ["criminal", "Criminal law"],
  ["general", "General"],
]);
const welcomeMessages = [
  "Order in court",
  "My Lord",
  "Case open",
  "Court is in session",
  "All rise",
  "Objection overruled",
  "Counsel is ready",
  "The bench welcomes you",
  "Burden of proof is yours",
  "Presumed innocent",
  "Precedent awaits",
  "Case law calls",
  "Brief in hand",
  "Evidence admitted",
  "The record shows",
  "Pro bono",
  "Due process",
  "Justice",
  "Contract's clear",
  "Witness is ready",
  "Verdict pending",
  "Rule of law",
  "Fair hearing",
  "Motion granted",
  "Your Honour",
  "Cross-examine this",
  "Off the record",
  "Statute of the day",
  "Bar exam ready",
  "Court adjourned",
];

let chats = [];
let active = null;
let busy = false;
let guest = false;
let guestHistory = [];
let signingUp = false;
function chooseWelcome() {
  const options = welcomeMessages.filter(message => message !== welcome.textContent);
  welcome.textContent = options[Math.floor(Math.random() * options.length)];
}

async function request(path, {
  method = "GET", body, accept = "application/json", authRequired = true, credentials = "same-origin",
} = {}) {
  const headers = {"Accept": accept};
  if (method !== "GET") headers["Content-Type"] = "application/json";
  let response;
  try {
    response = await fetch(path, {
      method,
      headers,
      body: body === undefined ? undefined : JSON.stringify(body),
      cache: "no-store",
      credentials,
    });
  } catch {
    throw new Error("Could not reach Laya. Try again.");
  }
  if (response.status === 401 && authRequired) {
    const sessionExpired = !workspace.hidden;
    showSignIn(sessionExpired ? "Your session expired. Sign in again." : "", sessionExpired);
    throw new Error("Sign-in required.");
  }
  if (!response.ok) {
    const data = await response.json().catch(() => null);
    const message = data?.message || data?.error || data?.detail;
    throw new Error(typeof message === "string" ? message : `Request failed (HTTP ${response.status}).`);
  }
  return response;
}

function setAccountMode(signUp) {
  signingUp = signUp;
  accountForm.setAttribute("action", signingUp ? "/auth/signup" : "/auth/signin");
  byId("password").autocomplete = signingUp ? "new-password" : "current-password";
  byId("username-hint").hidden = !signingUp;
  byId("password-hint").hidden = !signingUp;
  byId("entry-title").textContent = signingUp ? "Create your account" : "Welcome to Laya";
  byId("account-submit").textContent = signingUp ? "Create account" : "Sign in";
  byId("account-mode").textContent = signingUp ? "Back to sign in" : "Create an account";
}

function setEntryStatus(message, error = false) {
  const status = byId("entry-status");
  status.textContent = message;
  status.dataset.error = String(error);
}

function setGuestMode(enabled) {
  guest = enabled;
  guestHistory = [];
  byId("account-button").hidden = guest;
  byId("guest-exit").hidden = !guest;
  byId("guest-badge").hidden = !guest;
  byId("guest-notice").hidden = !guest;
  setSidebar(false);
}

function showSignIn(message = "", error = false) {
  if (accountDialog.open) accountDialog.close();
  if (confirmDialog.open) confirmDialog.close();
  workspace.hidden = true;
  setGuestMode(false);
  chats = [];
  showChat(null);
  questionInput.value = "";
  byId("profile-name").textContent = "";
  byId("profile-initial").textContent = "";
  byId("account-email").textContent = "";
  entry.hidden = false;
  const authFailed = new URLSearchParams(location.search).get("auth") === "failed";
  setEntryStatus(message || (authFailed
    ? "Google sign-in could not be completed. Try again."
    : "Sign in to save and revisit your chats."), authFailed || error);
  if (authFailed) history.replaceState(null, "", location.pathname);
  accountForm.reset();
  setAccountMode(false);
  entryOptions.hidden = false;
  byId("retry").hidden = true;
}

function setStatus(message, error = false, replying = false) {
  const status = byId("status");
  status.textContent = message;
  status.dataset.error = String(error);
  byId("reply-indicator").hidden = !replying;
}

function setSidebar(open) {
  workspace.classList.toggle("sidebar-open", open);
  sidebarToggle.setAttribute("aria-expanded", String(open));
}

function setBusy(value) {
  busy = value;
  stateSelect.disabled = value;
  secondaryStateSelect.disabled = value;
  for (const button of workspace.querySelectorAll("button")) {
    button.disabled = value;
  }
  questionInput.readOnly = value;
}

async function runAction(action) {
  if (busy) return;
  setStatus("");
  setBusy(true);
  try {
    await action();
  } catch (error) {
    if (!workspace.hidden) setStatus(error.message, true);
  } finally {
    setBusy(false);
  }
}

function chatPath(id) {
  return "/api/conversations/" + encodeURIComponent(id);
}

function renderList() {
  const list = byId("chat-list");
  list.replaceChildren();
  byId("empty-history").hidden = guest || chats.length > 0;
  for (const chat of chats) {
    const row = document.createElement("li");
    const button = document.createElement("button");
    button.type = "button";
    button.className = "btn btn-ghost";
    button.textContent = chat.title;
    button.title = chat.title;
    button.disabled = busy;
    if (chat.id === active?.id) button.setAttribute("aria-current", "true");
    button.onclick = () => {
      runAction(async () => {
        const fromMobileMenu = workspace.classList.contains("sidebar-open") && sidebarToggle.getClientRects().length > 0;
        setStatus("Loading chat…");
        const response = await request(chatPath(chat.id));
        showChat(await response.json());
        setSidebar(false);
        if (fromMobileMenu) byId("chat-title").focus();
        setStatus("");
      });
    };
    row.append(button);
    list.append(row);
  }
}

function addMessage(role, text, profile, animate = false) {
  const article = document.createElement("article");
  article.className = role === "user" ? "message user" : "message";
  if (animate) article.classList.add("message-enter");
  const label = document.createElement("p");
  label.className = "message-name";
  label.textContent = role === "user" ? "You" : profileLabels.get(profile) || "Laya";
  const content = document.createElement("p");
  content.className = "message-text";
  const value = document.createTextNode(text);
  content.append(value);
  article.append(label, content);
  transcript.append(article);
  welcome.hidden = true;
  return {article, value};
}

function showChat(chat) {
  active = chat;
  if (chat?.state) stateSelect.value = chat.state;
  if (chat?.secondary_state !== undefined) secondaryStateSelect.value = chat.secondary_state || "";
  if (stateSelect.value) refreshCoverage(stateSelect.value);
  byId("chat-title").textContent = chat?.title || "New chat";
  byId("delete-chat").hidden = guest || !chat;
  transcript.replaceChildren();
  chooseWelcome();
  welcome.hidden = false;
  questionInput.value = "";
  for (const message of chat?.messages || []) {
    addMessage(message.role, message.text);
  }
  renderList();
  scrollArea.scrollTop = scrollArea.scrollHeight;
}

async function openAccount(user) {
  setGuestMode(false);
  chats = [];
  showChat(null);
  const name = user.name || user.email || "Account";
  byId("profile-name").textContent = name;
  byId("profile-initial").textContent = [...name][0].toUpperCase();
  byId("account-email").textContent = user.email || name;
  entry.hidden = true;
  workspace.hidden = false;
  setStatus("");
  setBusy(true);
  try {
    await refreshList();
  } catch (error) {
    if (!workspace.hidden) setStatus(error.message, true);
  } finally {
    setBusy(false);
  }
}

async function refreshList() {
  const response = await request("/api/conversations");
  const data = await response.json();
  chats = data.conversations;
  const current = chats.find(chat => chat.id === active?.id);
  if (current) {
    active.title = current.title;
    byId("chat-title").textContent = current.title;
  }
  renderList();
}

async function createChat(title) {
  const response = await request("/api/conversations", {
    method: "POST",
    body: {title, state: stateSelect.value || null,
      secondary_state: secondaryStateSelect.value || null},
  });
  const chat = await response.json();
  chats = [chat, ...chats.filter(item => item.id !== chat.id)];
  showChat(chat);
  setSidebar(false);
}

async function saveJurisdiction() {
  const state = stateSelect.value;
  const secondary = secondaryStateSelect.value;
  sessionStorage.setItem("legal-state", state);
  sessionStorage.setItem("legal-secondary-state", secondary);
  if (secondary && secondary === state) {
    secondaryStateSelect.setCustomValidity("Choose a different state.");
    secondaryStateSelect.reportValidity();
    return false;
  }
  secondaryStateSelect.setCustomValidity("");
  if (!guest && active?.id && state) {
    const result = await request(chatPath(active.id) + "/jurisdiction", {
      method: "PUT", body: {state, secondary_state: secondary || null},
    });
    active.state = state;
    active.secondary_state = secondary || null;
  }
  if (state) await refreshCoverage(state);
  return Boolean(state);
}

async function refreshCoverage(state) {
  const badge = byId("coverage-indicator");
  try {
    const response = await request(`/api/coverage/${encodeURIComponent(state)}`, {authRequired: false});
    const data = await response.json();
    const count = data.layers?.filter(layer => layer.chunk_count > 0).length || 0;
    badge.textContent = data.available ? `${count}/4 layers indexed` : "Coverage unavailable";
    badge.title = data.layers?.filter(layer => layer.known_gaps?.length)
      .map(layer => `${layer.layer}: ${layer.known_gaps.join(", ")}`).join("\n") || "";
  } catch {
    badge.textContent = "Coverage unavailable";
  }
}

stateSelect.onchange = () => runAction(saveJurisdiction);
secondaryStateSelect.onchange = () => runAction(saveJurisdiction);

async function readReply(response, onChunk) {
  if (!response.headers.get("Content-Type")?.startsWith("text/event-stream")) {
    throw new Error("The server returned an unexpected reply.");
  }
  const reader = response.body.pipeThrough(new TextDecoderStream()).getReader();
  let buffer = "";
  try {
    while (true) {
      const {value, done} = await reader.read();
      if (done) break;
      buffer += value;
      const frames = buffer.split(/\r?\n\r?\n/);
      buffer = frames.pop();
      for (const frame of frames) {
        const lines = frame.split(/\r?\n/);
        const event = lines.find(line => line.startsWith("event:"))?.slice(6).trim();
        if (!event) continue;
        const data = JSON.parse(lines
          .filter(line => line.startsWith("data:"))
          .map(line => line.slice(5).replace(/^ /, ""))
          .join("\n"));
        if (event === "chunk") onChunk(data);
        if (event === "error") throw new Error(data.message || data.error || "The reply failed.");
        if (event === "done") return data;
      }
    }
  } finally {
    await reader.cancel().catch(() => {});
    reader.releaseLock();
  }
  throw new Error("The connection closed before the reply finished.");
}

function recentGuestHistory(history) {
  const encoder = new TextEncoder();
  const result = [];
  let bytes = 0;
  for (let index = history.length - 2; index >= 0 && result.length < 12; index -= 2) {
    const question = history[index];
    const answer = history[index + 1];
    bytes += encoder.encode(question.text).length + encoder.encode(answer.text).length;
    if (bytes > 8192) break;
    result.unshift(question, answer);
  }
  return result;
}

function confirmDeletion(title, detail, buttonText) {
  byId("confirm-title").textContent = title;
  byId("confirm-detail").textContent = detail;
  byId("confirm-delete").textContent = buttonText;
  confirmDialog.returnValue = "";
  return new Promise(resolve => {
    confirmDialog.addEventListener(
      "close",
      () => resolve(confirmDialog.returnValue === "confirm"),
      {once: true},
    );
    confirmDialog.showModal();
  });
}

byId("new-chat").onclick = () => {
  if (guest) {
    guestHistory = [];
    showChat(null);
    setSidebar(false);
    setStatus("");
    questionInput.focus();
    return;
  }
  runAction(async () => {
    setStatus("Creating chat…");
    await createChat();
    setStatus("");
    questionInput.focus();
  });
};

questionInput.addEventListener("keydown", event => {
  if (event.key !== "Enter" || event.shiftKey || event.isComposing || !keyboardComposer.matches) return;
  event.preventDefault();
  if (!busy && questionInput.value.trim()) byId("composer").requestSubmit();
});

byId("composer").onsubmit = event => {
  event.preventDefault();
  const question = questionInput.value.trim();
  if (!question) return;
  runAction(async () => {
    if (!await saveJurisdiction()) {
      throw new Error("Choose the state where the case was filed.");
    }
    setStatus("Waiting for a reply…", false, true);
    if (!guest && !active) {
      const title = [...question.replace(/\s+/g, " ")].slice(0, 60).join("");
      await createChat(title);
      questionInput.value = question;
    }
    const pending = addMessage("user", question, undefined, true);
    const sections = new Map();
    scrollArea.scrollTop = scrollArea.scrollHeight;
    try {
      const response = await request(guest ? "/api/guest/messages" : chatPath(active.id) + "/messages", {
        method: "POST",
        body: guest ? {question, history: guestHistory, state: stateSelect.value,
          secondary_state: secondaryStateSelect.value || null} : {question},
        accept: "text/event-stream",
        authRequired: !guest,
        credentials: guest ? "omit" : "same-origin",
      });
      const result = await readReply(response, ({profile, text}) => {
        if (typeof text !== "string" || !text) return;
        const nearBottom = scrollArea.scrollHeight - scrollArea.scrollTop - scrollArea.clientHeight < 100;
        if (!sections.size) setStatus("Receiving reply…", false, true);
        if (!sections.has(profile)) sections.set(profile, addMessage("assistant", "", profile, true));
        sections.get(profile).value.appendData(text);
        if (nearBottom) scrollArea.scrollTop = scrollArea.scrollHeight;
      });
      if (!sections.size) {
        addMessage("assistant", result.reply || "", undefined, true);
        scrollArea.scrollTop = scrollArea.scrollHeight;
      }
      questionInput.value = "";
      if (guest) {
        guestHistory = recentGuestHistory([
          ...guestHistory,
          {role: "user", text: question},
          {role: "assistant", text: result.reply},
        ]);
        setStatus("Reply received.");
        return;
      }
      setStatus("Reply saved.");
    } catch (error) {
      if (!sections.size) {
        pending.article.remove();
        welcome.hidden = transcript.childElementCount > 0;
      }
      throw new Error(sections.size ? `Reply interrupted. ${error.message}` : error.message);
    }
    try {
      await refreshList();
    } catch (error) {
      if (!workspace.hidden) setStatus(`Reply saved. ${error.message}`, true);
    }
  });
};

byId("delete-chat").onclick = async () => {
  const chat = active;
  if (!chat || busy) return;
  if (!await confirmDeletion("Delete this chat?", "This permanently deletes its saved messages.", "Delete chat")) return;
  runAction(async () => {
    await request(chatPath(chat.id), {method: "DELETE"});
    chats = chats.filter(item => item.id !== chat.id);
    showChat(null);
    setStatus("Chat deleted.");
  });
};

sidebarToggle.onclick = () => {
  const open = !workspace.classList.contains("sidebar-open");
  setSidebar(open);
  if (open) byId("new-chat").focus();
};
byId("sidebar").addEventListener("keydown", event => {
  if (event.key !== "Escape" || sidebarToggle.getClientRects().length === 0) return;
  setSidebar(false);
  sidebarToggle.focus();
});
byId("continue-guest").onclick = () => {
  setGuestMode(true);
  chats = [];
  showChat(null);
  setStatus("");
  entry.hidden = true;
  workspace.hidden = false;
  if (keyboardComposer.matches) questionInput.focus({preventScroll: true});
  else byId("chat-title").focus();
};
byId("guest-exit").onclick = () => {
  showSignIn("Guest chat cleared. Sign in to save your chats.");
  byId("username").focus();
};
byId("account-button").onclick = () => accountDialog.showModal();
byId("close-account").onclick = () => accountDialog.close();
byId("sign-out").onclick = () => {
  accountDialog.close();
  runAction(async () => {
    await request("/auth/logout", {method: "POST", body: {}});
    showSignIn("Signed out.");
  });
};
byId("delete-account").onclick = async () => {
  accountDialog.close();
  if (!await confirmDeletion(
    "Delete your account?",
    "This permanently deletes your Laya account and all of its saved chats.",
    "Delete account",
  )) return;
  runAction(async () => {
    await request("/api/account", {method: "DELETE"});
    showSignIn("Your Laya account was deleted.");
  });
};

async function boot() {
  byId("retry").hidden = true;
  entryOptions.hidden = true;
  setEntryStatus("Checking your session…");
  showAvailableSignInOptions();
  if (stateSelect.value) refreshCoverage(stateSelect.value);
  try {
    const response = await request("/api/me");
    await openAccount(await response.json());
  } catch (error) {
    if (entryOptions.hidden) {
      setEntryStatus(error.message, true);
      byId("retry").hidden = false;
    }
  }
}

async function showAvailableSignInOptions() {
  try {
    const response = await request("/api/features", {authRequired: false, credentials: "omit"});
    const features = await response.json();
    byId("sign-in").hidden = features.google_sign_in !== true;
  } catch {
    byId("sign-in").hidden = true;
  }
}

byId("account-mode").onclick = () => {
  setAccountMode(!signingUp);
  byId("password").value = "";
  setEntryStatus(signingUp ? "Create an account to save your chats." : "Sign in to open your saved chats.");
  byId("username").focus();
};

accountForm.onsubmit = async event => {
  event.preventDefault();
  if (entryOptions.inert) return;
  const username = byId("username").value.trim().toLowerCase();
  const password = byId("password").value;
  entryOptions.inert = true;
  setEntryStatus(signingUp ? "Creating your account…" : "Signing in…");
  try {
    const response = await request(signingUp ? "/auth/signup" : "/auth/signin", {
      method: "POST",
      body: {username, password},
      authRequired: false,
    });
    await openAccount(await response.json());
  } catch (error) {
    setEntryStatus(error.message, true);
  } finally {
    byId("password").value = "";
    entryOptions.inert = false;
  }
};

byId("retry").onclick = boot;
boot();
