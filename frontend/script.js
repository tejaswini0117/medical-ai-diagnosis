const API_BASE = "http://localhost:5000/api";

let currentFile = null;
let probChart = null;
let lastResult = null;

/* ==========================
   DARK MODE
========================== */

document.addEventListener("DOMContentLoaded", () => {
    const darkToggle = document.getElementById("darkToggle");

    if (localStorage.getItem("dark") === "1") {
        document.body.classList.add("dark");
        darkToggle.textContent = "☀️";
    } else {
        darkToggle.textContent = "🌙";
    }

    darkToggle.addEventListener("click", () => {
        document.body.classList.toggle("dark");

        const darkEnabled =
            document.body.classList.contains("dark");

        localStorage.setItem(
            "dark",
            darkEnabled ? "1" : "0"
        );

        darkToggle.textContent =
            darkEnabled ? "☀️" : "🌙";
    });

    setupDragAndDrop();
    renderHistory();
});

/* ==========================
   DRAG & DROP
========================== */

function setupDragAndDrop() {
    const uploadArea =
        document.getElementById("uploadArea");

    const fileInput =
        document.getElementById("fileInput");

    uploadArea.addEventListener("click", () => {
        fileInput.click();
    });

    fileInput.addEventListener("change", (e) => {
        if (e.target.files.length) {
            handleFile(e.target.files[0]);
        }
    });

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

        if (file) {
            handleFile(file);
        }
    });
}

/* ==========================
   HANDLE FILE
========================== */

function handleFile(file) {
    const validTypes = [
        "image/jpeg",
        "image/png",
        "image/jpg"
    ];

    const isDicom =
        file.name.toLowerCase().endsWith(".dcm");

    if (
        !validTypes.includes(file.type) &&
        !isDicom
    ) {
        showToast(
            "Only JPG, PNG, DICOM supported.",
            "error"
        );
        return;
    }

    if (file.size > 10 * 1024 * 1024) {
        showToast("Max 10 MB", "error");
        return;
    }

    currentFile = file;

    const reader = new FileReader();

    reader.onload = (e) => {
        document.getElementById(
            "previewImg"
        ).src = e.target.result;

        document.getElementById(
            "origImg"
        ).src = e.target.result;
    };

    reader.readAsDataURL(file);

    document.getElementById(
        "fileName"
    ).textContent = file.name;

    document.getElementById(
        "fileSize"
    ).textContent = formatBytes(file.size);

    document.getElementById(
        "uploadArea"
    ).style.display = "none";

    document.getElementById(
        "previewWrap"
    ).style.display = "flex";

    document.getElementById(
        "results"
    ).style.display = "none";
}

/* ==========================
   RESET
========================== */

function resetUpload() {
    currentFile = null;

    document.getElementById(
        "fileInput"
    ).value = "";

    document.getElementById(
        "uploadArea"
    ).style.display = "block";

    document.getElementById(
        "previewWrap"
    ).style.display = "none";

    document.getElementById(
        "progressWrap"
    ).style.display = "none";

    document.getElementById(
        "results"
    ).style.display = "none";
}

/* ==========================
   ANALYZE IMAGE
========================== */

async function analyzeImage() {
    if (!currentFile) {
        showToast(
            "Please choose an image first.",
            "error"
        );
        return;
    }

    const previewWrap =
        document.getElementById("previewWrap");

    const progressWrap =
        document.getElementById("progressWrap");

    const progressFill =
        document.getElementById("progressFill");

    try {
        previewWrap.style.display = "none";
        progressWrap.style.display = "block";

        animateProgress();

        const formData = new FormData();

        formData.append(
            "image",
            currentFile
        );

        const response = await fetch(
            `${API_BASE}/diagnose`,
            {
                method: "POST",
                body: formData
            }
        );

        const data = await response.json();

        if (
            !response.ok ||
            !data.success
        ) {
            throw new Error(
                data.message ||
                "Diagnosis failed."
            );
        }

        lastResult = data;

        displayResults(data);

        saveToHistory(
            data,
            currentFile.name
        );

        showToast(
            "Analysis completed.",
            "success"
        );
    } catch (err) {
        showToast(
            err.message,
            "error"
        );

        previewWrap.style.display = "flex";
    } finally {
        progressWrap.style.display = "none";
        progressFill.style.width = "0%";
    }
}

/* ==========================
   DISPLAY RESULTS
========================== */

function displayResults(data) {
    const results =
        document.getElementById("results");

    results.style.display = "block";

    results.classList.add("fade-in");

    results.scrollIntoView({
        behavior: "smooth"
    });

    const isNormal =
        data.prediction === "Normal";

    const diagnosisBadge =
        document.getElementById(
            "diagnosisBadge"
        );

    diagnosisBadge.className =
        isNormal
            ? "diagnosis-badge"
            : "diagnosis-badge disease";

    document.getElementById(
        "diagnosisIcon"
    ).textContent =
        isNormal ? "✓" : "⚠";

    document.getElementById(
        "diagnosisText"
    ).textContent =
        data.prediction;

    document.getElementById(
        "gradImg"
    ).src =
        data.gradcam_image;

    animateRing(data.confidence);

    document.getElementById(
        "confPercent"
    ).textContent =
        data.confidence + "%";

    document.getElementById(
        "reportText"
    ).textContent =
        data.report_text;

    document.getElementById(
        "resultDisclaimer"
    ).textContent =
        data.disclaimer;

    renderChart(
        data.all_probabilities
    );
}

/* ==========================
   RING ANIMATION
========================== */

function animateRing(percent) {
    const circumference = 326.7;

    const offset =
        circumference -
        (percent / 100) *
            circumference;

    const ring =
        document.getElementById(
            "ringFill"
        );

    ring.style.strokeDashoffset =
        circumference;

    requestAnimationFrame(() => {
        ring.style.strokeDashoffset =
            offset;
    });
}

/* ==========================
   CHART
========================== */

function renderChart(probs) {
    const ctx =
        document
            .getElementById("probChart")
            .getContext("2d");

    const labels =
        Object.keys(probs);

    const values =
        Object.values(probs);

    const colors = labels.map(
        (label) =>
            label === "Normal"
                ? "#27ae60"
                : "#e74c3c"
    );

    if (probChart) {
        probChart.destroy();
    }

    probChart = new Chart(ctx, {
        type: "bar",
        data: {
            labels,
            datasets: [
                {
                    data: values,
                    backgroundColor:
                        colors,
                    borderRadius: 6
                }
            ]
        },
        options: {
            responsive: true,
            plugins: {
                legend: {
                    display: false
                }
            },
            scales: {
                y: {
                    min: 0,
                    max: 100,
                    ticks: {
                        callback:
                            (value) =>
                                value + "%"
                    }
                },
                x: {
                    grid: {
                        display: false
                    }
                }
            }
        }
    });
}

/* ==========================
   IMAGE TOGGLE
========================== */

function showImg(type) {
    const orig =
        document.getElementById(
            "origImg"
        );

    const grad =
        document.getElementById(
            "gradImg"
        );

    const caption =
        document.getElementById(
            "imgCaption"
        );

    const origBtn =
        document.getElementById(
            "origBtn"
        );

    const gradBtn =
        document.getElementById(
            "gradBtn"
        );

    if (type === "original") {
        orig.style.display = "block";
        grad.style.display = "none";

        caption.textContent =
            "Original Chest X-Ray";

        origBtn.classList.add(
            "active"
        );

        gradBtn.classList.remove(
            "active"
        );
    } else {
        orig.style.display = "none";
        grad.style.display = "block";

        caption.textContent =
            "Grad-CAM Visualization";

        gradBtn.classList.add(
            "active"
        );

        origBtn.classList.remove(
            "active"
        );
    }
}

/* ==========================
   HISTORY
========================== */

function saveToHistory(
    data,
    filename
) {
    const history =
        JSON.parse(
            localStorage.getItem(
                "mediscan_history"
            ) || "[]"
        );

    history.unshift({
        id: data.report_id,
        date:
            new Date().toLocaleString(),
        filename,
        diagnosis:
            data.prediction,
        confidence:
            data.confidence
    });

    history.splice(10);

    localStorage.setItem(
        "mediscan_history",
        JSON.stringify(history)
    );

    renderHistory();
}

function renderHistory() {
    const tbody =
        document.getElementById(
            "historyBody"
        );

    const history =
        JSON.parse(
            localStorage.getItem(
                "mediscan_history"
            ) || "[]"
        );

    if (!history.length) {
        tbody.innerHTML = `
        <tr>
            <td colspan="5" class="empty-row">
                No reports available.
            </td>
        </tr>`;
        return;
    }

    tbody.innerHTML = history
        .map((item) => {
            const color =
                item.diagnosis ===
                "Normal"
                    ? "#27ae60"
                    : "#e74c3c";

            return `
            <tr>
                <td>${item.id}</td>
                <td>${item.date}</td>
                <td>${item.filename}</td>
                <td style="color:${color};font-weight:700">
                    ${item.diagnosis}
                </td>
                <td>${item.confidence}%</td>
            </tr>
        `;
        })
        .join("");
}

function clearHistory() {
    localStorage.removeItem(
        "mediscan_history"
    );

    renderHistory();
}

/* ==========================
   DOWNLOAD PDF
========================== */

async function downloadReport() {
    if (!lastResult) return;

    try {
        const response =
            await fetch(
                `${API_BASE}/generate-report`,
                {
                    method: "POST",
                    headers: {
                        "Content-Type":
                            "application/json"
                    },
                    body: JSON.stringify(
                        lastResult
                    )
                }
            );

        const blob =
            await response.blob();

        const url =
            URL.createObjectURL(
                blob
            );

        const a =
            document.createElement(
                "a"
            );

        a.href = url;

        a.download =
            `MediScan_Report_${lastResult.report_id}.pdf`;

        document.body.appendChild(
            a
        );

        a.click();

        a.remove();

        URL.revokeObjectURL(url);
    } catch (err) {
        showToast(
            "Unable to generate PDF.",
            "error"
        );
    }
}

/* ==========================
   PROGRESS
========================== */

function animateProgress() {
    const fill =
        document.getElementById(
            "progressFill"
        );

    setTimeout(() => {
        fill.style.width = "30%";
    }, 300);

    setTimeout(() => {
        fill.style.width = "60%";
    }, 800);

    setTimeout(() => {
        fill.style.width = "85%";
    }, 1500);
}

/* ==========================
   TOAST
========================== */

function showToast(
    message,
    type = "info"
) {
    const existing =
        document.querySelector(
            ".toast"
        );

    if (existing) {
        existing.remove();
    }

    const toast =
        document.createElement(
            "div"
        );

    toast.className = "toast";

    const bg =
        type === "error"
            ? "#e74c3c"
            : type === "success"
            ? "#27ae60"
            : "#4a90d9";

    Object.assign(
        toast.style,
        {
            position: "fixed",
            right: "20px",
            bottom: "20px",
            background: bg,
            color: "#fff",
            padding:
                "12px 18px",
            borderRadius:
                "10px",
            zIndex: "9999",
            boxShadow:
                "0 6px 18px rgba(0,0,0,.2)"
        }
    );

    toast.textContent =
        message;

    document.body.appendChild(
        toast
    );

    setTimeout(() => {
        toast.remove();
    }, 4000);
}

/* ==========================
   FORMAT BYTES
========================== */

function formatBytes(bytes) {
    if (bytes < 1024)
        return bytes + " B";

    if (
        bytes <
        1024 * 1024
    ) {
        return (
            (
                bytes / 1024
            ).toFixed(1) +
            " KB"
        );
    }

    return (
        (
            bytes /
            (1024 * 1024)
        ).toFixed(1) +
        " MB"
    );
}

renderHistory();