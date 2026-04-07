const uploadArea = document.getElementById("upload-area");
const fileInput = document.getElementById("file-input");
const progress = document.getElementById("progress");
const progressText = document.getElementById("progress-text");
const results = document.getElementById("results");
const gallery = document.getElementById("gallery");
const countEl = document.getElementById("count");
const errorDiv = document.getElementById("error");
const errorText = document.getElementById("error-text");

let currentJobId = null;

// Upload area interactions
uploadArea.addEventListener("click", () => fileInput.click());

uploadArea.addEventListener("dragover", (e) => {
    e.preventDefault();
    uploadArea.classList.add("drag-over");
});

uploadArea.addEventListener("dragleave", () => {
    uploadArea.classList.remove("drag-over");
});

uploadArea.addEventListener("drop", (e) => {
    e.preventDefault();
    uploadArea.classList.remove("drag-over");
    const file = e.dataTransfer.files[0];
    if (file && file.type === "application/pdf") {
        uploadFile(file);
    } else {
        showError("PDF 파일만 업로드할 수 있습니다.");
    }
});

fileInput.addEventListener("change", () => {
    if (fileInput.files[0]) {
        uploadFile(fileInput.files[0]);
    }
});

async function uploadFile(file) {
    // Reset UI
    hideAll();
    progress.classList.remove("hidden");
    progressText.textContent = `"${file.name}" 처리 중...`;

    const formData = new FormData();
    formData.append("pdf", file);

    try {
        const response = await fetch("/upload", {
            method: "POST",
            body: formData,
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "업로드 실패");
        }

        currentJobId = data.job_id;
        showResults(data);
    } catch (err) {
        showError(err.message);
    }
}

function showResults(data) {
    hideAll();

    if (data.count === 0) {
        showError("PDF에서 그림을 찾지 못했습니다. 그림이 포함된 PDF를 업로드해 주세요.");
        return;
    }

    countEl.textContent = data.count;
    gallery.innerHTML = "";

    data.figures.forEach((fig) => {
        const card = document.createElement("div");
        card.className = "figure-card";
        card.innerHTML = `
            <img src="${fig.url}" alt="${fig.filename}" loading="lazy">
            <div class="figure-info">
                <div class="figure-meta">
                    <span class="page-badge">p.${fig.page}</span>
                    <span class="dimensions">${fig.width} x ${fig.height}</span>
                </div>
                <button class="btn-download" onclick="downloadSingle('${fig.url}', '${fig.filename}')">
                    저장
                </button>
            </div>
        `;
        gallery.appendChild(card);
    });

    results.classList.remove("hidden");
}

function downloadSingle(url, filename) {
    const a = document.createElement("a");
    a.href = url;
    a.download = filename;
    a.click();
}

document.getElementById("download-all").addEventListener("click", () => {
    if (currentJobId) {
        window.location.href = `/download/${currentJobId}`;
    }
});

document.getElementById("reset").addEventListener("click", reset);
document.getElementById("error-reset").addEventListener("click", reset);

function reset() {
    if (currentJobId) {
        fetch(`/cleanup/${currentJobId}`, { method: "DELETE" }).catch(() => {});
        currentJobId = null;
    }
    fileInput.value = "";
    hideAll();
    uploadArea.classList.remove("hidden");
}

function showError(msg) {
    hideAll();
    errorText.textContent = msg;
    errorDiv.classList.remove("hidden");
}

function hideAll() {
    uploadArea.classList.add("hidden");
    progress.classList.add("hidden");
    results.classList.add("hidden");
    errorDiv.classList.add("hidden");
}

// Show upload area initially
uploadArea.classList.remove("hidden");
