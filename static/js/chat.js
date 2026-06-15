// ─── Thread ID (persisted across page refreshes) ────────────────────────────
let threadId = localStorage.getItem("thread_id");

if (!threadId) {
    threadId = crypto.randomUUID();
    localStorage.setItem("thread_id", threadId);
}

// ─── Load & display the user's uploaded documents ───────────────────────────
async function loadDocuments() {

    const response = await fetch("/documents");
    const docs = await response.json();

    const container = document.getElementById("document-list");
    container.innerHTML = "";

    if (docs.length === 0) {
        container.innerHTML = "<p style='color:#9ca3af;font-size:13px;'>No documents yet.</p>";
        return;
    }

    docs.forEach(doc => {
        container.innerHTML += `<div class="doc-item">📄 ${doc.filename}</div>`;
    });
}

loadDocuments();   // run on page load

// ─── Upload form submit ──────────────────────────────────────────────────────
document
    .getElementById("uploadForm")
    .addEventListener("submit", async (e) => {

        e.preventDefault();   // stop native browser form submit

        const file = document.getElementById("fileInput").files[0];

        if (!file) {
            alert("Please select a file first.");
            return;
        }

        const btn = e.target.querySelector("button[type='submit']");
        btn.disabled = true;
        btn.textContent = "Uploading…";

        try {
            const formData = new FormData();
            formData.append("file", file);   // key must match request.files["file"]

            const response = await fetch("/upload", {
                method: "POST",
                body: formData
            });

            const result = await response.json();

            if (result.status === "success") {
                btn.textContent = "✅ Uploaded!";
                loadDocuments();   // refresh the document list
            } else {
                btn.textContent = "❌ Failed";
                console.error("Upload error:", result);
            }

        } catch (error) {
            btn.textContent = "❌ Error";
            console.error("Upload exception:", error);
        } finally {
            setTimeout(() => {
                btn.disabled = false;
                btn.textContent = "Upload Document";
            }, 2000);
        }
    });

// ─── Send button (ask a question) ───────────────────────────────────────────
document
    .getElementById("sendBtn")
    .addEventListener("click", async () => {

        const question = document.getElementById("question").value.trim();

        if (!question) return;

        console.log("Sending:", question);

        // Show user message immediately
        document.getElementById("chat-messages").innerHTML +=
            `<div><b>You:</b> ${question}</div>
             <div id="thinking"><b>AI:</b> <em>Thinking…</em></div>`;

        document.getElementById("question").value = "";

        try {
            const response = await fetch("/ask", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ question, thread_id: threadId })
            });

            const result = await response.json();

            // Replace the "Thinking…" placeholder with the real answer
            const thinking = document.getElementById("thinking");
            if (thinking) {
                thinking.id = "";
                thinking.innerHTML = `<b>AI:</b> ${result.answer}`;
            }

        } catch (error) {
            console.error(error);
            const thinking = document.getElementById("thinking");
            if (thinking) {
                thinking.id = "";
                thinking.innerHTML = `<b>AI:</b> ❌ Error — check console.`;
            }
        }
    });