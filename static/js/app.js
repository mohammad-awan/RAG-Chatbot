const API_BASE_URL = window.location.origin;

const fileInput = document.getElementById("fileInput");
const fileName = document.getElementById("fileName");
const uploadBtn = document.getElementById("uploadBtn");
const uploadStatus = document.getElementById("uploadStatus");

const refreshBtn = document.getElementById("refreshBtn");
const documentsList = document.getElementById("documentsList");

const selectedDoc = document.getElementById("selectedDoc");
const selectedStatus = document.getElementById("selectedStatus");

const messages = document.getElementById("messages");
const questionInput = document.getElementById("questionInput");
const askBtn = document.getElementById("askBtn");
const chatStatus = document.getElementById("chatStatus");

let documents = [];
let selectedDocument = null;

fileInput.addEventListener("change", () => {
  const file = fileInput.files[0];

  if (file) {
    fileName.textContent = file.name;
  } else {
    fileName.textContent = "Choose a document";
  }
});

uploadBtn.addEventListener("click", uploadDocument);
refreshBtn.addEventListener("click", loadDocuments);
askBtn.addEventListener("click", askQuestion);

questionInput.addEventListener("keydown", (event) => {
  if (event.key === "Enter" && !event.shiftKey) {
    event.preventDefault();
    askQuestion();
  }
});

async function uploadDocument() {
  const file = fileInput.files[0];

  if (!file) {
    setStatus(uploadStatus, "Please select a PDF or CSV file first.");
    return;
  }

  const formData = new FormData();
  formData.append("file", file);

  try {
    uploadBtn.disabled = true;
    setStatus(uploadStatus, "Uploading document...", true);

    const response = await fetch(`${API_BASE_URL}/documents/upload`, {
      method: "POST",
      body: formData,
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || "Upload failed.");
    }

    setStatus(
      uploadStatus,
      "Uploaded successfully. Processing has started."
    );

    fileInput.value = "";
    fileName.textContent = "Choose a document";

    await loadDocuments();

  } catch (error) {
    setStatus(uploadStatus, error.message);
  } finally {
    uploadBtn.disabled = false;
  }
}

async function loadDocuments() {
  try {
    refreshBtn.disabled = true;
    documentsList.innerHTML = `
      <div class="empty-state">
        <span class="loader"></span>Loading documents...
      </div>
    `;

    const response = await fetch(`${API_BASE_URL}/documents`);
    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || "Could not load documents.");
    }

    documents = data;
    renderDocuments();

  } catch (error) {
    documentsList.innerHTML = `
      <div class="empty-state">${escapeHtml(error.message)}</div>
    `;
  } finally {
    refreshBtn.disabled = false;
  }
}

function renderDocuments() {
  if (!documents.length) {
    documentsList.innerHTML = `
      <div class="empty-state">No documents found.</div>
    `;
    return;
  }

  documentsList.innerHTML = "";

  documents.forEach((doc) => {
    const card = document.createElement("div");
    card.className = "document-card";

    if (selectedDocument && selectedDocument.id === doc.id) {
      card.classList.add("active");
      selectedDocument = doc;
      updateSelectedDocumentUI(doc);
    }

    card.innerHTML = `
      <div class="document-name">${escapeHtml(doc.filename)}</div>
      <div class="document-meta">
        <span>${escapeHtml(doc.file_type.toUpperCase())}</span>
        <span class="badge ${escapeHtml(doc.status)}">
          ${escapeHtml(doc.status)}
        </span>
      </div>
    `;

    card.addEventListener("click", () => {
      selectedDocument = doc;
      updateSelectedDocumentUI(doc);
      renderDocuments();
    });

    documentsList.appendChild(card);
  });
}

function updateSelectedDocumentUI(doc) {
  selectedDoc.textContent = doc.filename;
  selectedStatus.textContent = doc.status;
}

async function askQuestion() {
  const question = questionInput.value.trim();

  if (!selectedDocument) {
    setStatus(chatStatus, "Please select a document first.");
    return;
  }

  if (selectedDocument.status !== "ready") {
    setStatus(
      chatStatus,
      `Document is not ready yet. Current status: ${selectedDocument.status}`
    );
    return;
  }

  if (!question) {
    setStatus(chatStatus, "Please write a question first.");
    return;
  }

  addUserMessage(question);
  questionInput.value = "";

  try {
    askBtn.disabled = true;
    setStatus(chatStatus, "Thinking...", true);

    const response = await fetch(
      `${API_BASE_URL}/documents/${selectedDocument.id}/ask`,
      {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ question }),
      }
    );

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || "Question failed.");
    }

    addBotMessage(data.answer, data.sources || []);
    setStatus(chatStatus, "");

  } catch (error) {
    addBotMessage(error.message, []);
    setStatus(chatStatus, "");
  } finally {
    askBtn.disabled = false;
  }
}

function addUserMessage(text) {
  const message = document.createElement("div");
  message.className = "message user-message";

  message.innerHTML = `
    <div class="bubble">${escapeHtml(text)}</div>
  `;

  messages.appendChild(message);
  scrollMessagesToBottom();
}

function addBotMessage(text, sources) {
  const message = document.createElement("div");
  message.className = "message bot-message";

  let sourcesHtml = "";

  if (sources.length > 0) {
    const chips = sources
      .map((source) => {
        const sourceText = source.source_ref || "Unknown source";
        return `
          <span class="source-chip">
            ${escapeHtml(sourceText)}
          </span>
        `;
      })
      .join("");

    sourcesHtml = `
      <div class="sources">
        <strong>Source References</strong>
        <div>${chips}</div>
      </div>
    `;
  }

  message.innerHTML = `
    <div class="avatar">AI</div>
    <div class="bubble">
      <strong>Answer</strong>
      <div class="answer-text">${escapeHtml(text)}</div>
      ${sourcesHtml}
    </div>
  `;

  messages.appendChild(message);
  scrollMessagesToBottom();
}

function setStatus(element, text, loading = false) {
  if (!text) {
    element.innerHTML = "";
    return;
  }

  element.innerHTML = loading
    ? `<span class="loader"></span>${escapeHtml(text)}`
    : escapeHtml(text);
}

function scrollMessagesToBottom() {
  messages.scrollTop = messages.scrollHeight;
}

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

loadDocuments();

setInterval(() => {
  loadDocuments();
}, 10000);