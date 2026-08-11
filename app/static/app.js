const $ = (selector) => document.querySelector(selector);
const messages = $("#messages");
let activeRepoId = "";
let chatHistory = [];

const modeDescriptions = {
  auto: "DevMind chooses the best engineering workflow from your question.",
  explain: "Trace functions, decisions, dependencies, and data flow.",
  document: "Produce concise implementation documentation from the code.",
  debug: "Retrieve likely failure points and suggest a grounded fix.",
  duplicates: "Compare related code to spot repeated logic and refactoring opportunities."
};

function escapeHtml(value) {
  return value.replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;").replaceAll('"', "&quot;").replaceAll("'", "&#039;");
}

function renderMarkdown(markdown) {
  const blocks = [];
  let text = escapeHtml(markdown).replace(/```(?:[\w-]+)?\n?([\s\S]*?)```/g, (_, code) => {
    blocks.push(`<pre><code>${code.trim()}</code></pre>`);
    return `@@BLOCK${blocks.length - 1}@@`;
  });
  text = text.replace(/`([^`]+)`/g, "<code>$1</code>").replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>");
  const lines = text.split("\n"); let html = "", inList = false;
  for (const line of lines) {
    if (/^@@BLOCK\d+@@$/.test(line)) { if (inList) { html += "</ul>"; inList=false; } html += line; }
    else if (/^###\s+/.test(line)) { if (inList) { html += "</ul>"; inList=false; } html += `<h3>${line.slice(4)}</h3>`; }
    else if (/^##\s+/.test(line)) { if (inList) { html += "</ul>"; inList=false; } html += `<h2>${line.slice(3)}</h2>`; }
    else if (/^#\s+/.test(line)) { if (inList) { html += "</ul>"; inList=false; } html += `<h1>${line.slice(2)}</h1>`; }
    else if (/^[-*]\s+/.test(line)) { if (!inList) { html += "<ul>"; inList=true; } html += `<li>${line.slice(2)}</li>`; }
    else { if (inList) { html += "</ul>"; inList=false; } if (line.trim()) html += `<p>${line}</p>`; }
  }
  if (inList) html += "</ul>";
  return html.replace(/@@BLOCK(\d+)@@/g, (_, index) => blocks[index]);
}

function addQuestion(text) {
  const article = document.createElement("article"); article.className = "message";
  article.innerHTML = `<div class="message-label">Your question</div><div class="question-bubble"></div>`;
  article.querySelector(".question-bubble").textContent = text;
  messages.append(article); scrollToBottom();
}

function addAnswer(data) {
  const article = document.createElement("article"); article.className = "message";
  const sources = data.sources.map((source) => `<span class="source">${escapeHtml(source.file_path)}:${source.start_line}–${source.end_line}</span>`).join("");
  article.innerHTML = `<div class="message-label">DevMind · ${escapeHtml(data.task)}</div><div class="answer">${renderMarkdown(data.answer)}<div class="sources">${sources}</div></div>`;
  messages.append(article); scrollToBottom();
}

function showLoading() { const item = document.createElement("article"); item.id = "loading"; item.className = "message"; item.innerHTML = '<div class="message-label">DevMind is reading the code</div><div class="loading"><span></span><span></span><span></span></div>'; messages.append(item); scrollToBottom(); }
function scrollToBottom() { messages.scrollTop = messages.scrollHeight; }
function setIndexStatus(text, type = "") { const status = $("#index-status"); status.textContent = text; status.className = `index-note ${type}`; }

$("#task").addEventListener("change", (event) => { $("#mode-copy").textContent = modeDescriptions[event.target.value]; });

$("#index-form").addEventListener("submit", async (event) => {
  event.preventDefault(); const button = $("#index-button"); const path = $("#repo-path").value.trim(); const requestedId = $("#repo-id").value.trim();
  button.disabled = true; button.innerHTML = "Indexing… <span>◌</span>"; setIndexStatus("Reading files and creating semantic index…");
  try {
    const response = await fetch("/repos/index", { method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify({path, repo_id:requestedId || null}) });
    const data = await response.json(); if (!response.ok) throw new Error(data.detail || "Indexing failed");
    activeRepoId = data.repo_id; $("#repo-id").value = activeRepoId; $("#chat-title").textContent = `Exploring ${activeRepoId}`;
    setIndexStatus(`✓ ${data.files_and_chunks} code chunks indexed successfully.`, "success");
  } catch (error) { setIndexStatus(error.message, "error"); }
  finally { button.disabled = false; button.innerHTML = "Index codebase <span>→</span>"; }
});

async function sendQuestion(question) {
  if (!activeRepoId) { setIndexStatus("Index a repository before asking a question.", "error"); $("#repo-path").focus(); return; }
  if (!question) return;
  const welcome = $(".welcome-card"); if (welcome) welcome.remove(); addQuestion(question); showLoading(); const button = $("#send-button"); button.disabled = true;
  try {
    const response = await fetch("/chat", { method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify({repo_id:activeRepoId, message:question, task:$("#task").value, history:chatHistory.slice(-6)}) });
    const data = await response.json(); if (!response.ok) throw new Error(data.detail || "Unable to generate an answer");
    chatHistory.push({role:"user", content:question}, {role:"assistant", content:data.answer}); addAnswer(data);
  } catch (error) { addAnswer({task:"error", answer:`**Could not complete the request.**\n\n${error.message}`, sources:[]}); }
  finally { $("#loading")?.remove(); button.disabled = false; }
}

$("#chat-form").addEventListener("submit", (event) => { event.preventDefault(); const field=$("#question"); const question=field.value.trim(); field.value=""; field.style.height="auto"; sendQuestion(question); });
$("#question").addEventListener("input", (event) => { event.target.style.height="auto"; event.target.style.height=`${Math.min(event.target.scrollHeight,130)}px`; });
$("#question").addEventListener("keydown", (event) => { if (event.key === "Enter" && (event.ctrlKey || event.metaKey)) { event.preventDefault(); $("#chat-form").requestSubmit(); } });
document.querySelectorAll("[data-question]").forEach((button) => button.addEventListener("click", () => sendQuestion(button.dataset.question)));
$("#clear-button").addEventListener("click", () => { chatHistory=[]; messages.innerHTML='<article class="welcome-card"><div class="spark">✦</div><h3>Fresh perspective.</h3><p>Your repository remains indexed. Ask another question whenever you are ready.</p></article>'; });
