// Basic configuration
const API_BASE = "http://localhost:8000";

const els = {
  apiStatus: document.getElementById("api-status"),
  now: document.getElementById("now"),
  studentForm: document.getElementById("student-form"),
  studentId: document.getElementById("student-id"),
  studentName: document.getElementById("student-name"),
  studentEmail: document.getElementById("student-email"),
  studentCourse: document.getElementById("student-course"),
  studentFormMsg: document.getElementById("student-form-message"),
  studentsBody: document.getElementById("students-body"),
  refreshStudents: document.getElementById("refresh-students"),
  selectedStudentLabel: document.getElementById("selected-student-label"),
  startCamera: document.getElementById("start-camera"),
  stopCamera: document.getElementById("stop-camera"),
  captureRegister: document.getElementById("capture-register"),
  captureRecognize: document.getElementById("capture-recognize"),
  video: document.getElementById("video"),
  canvas: document.getElementById("canvas"),
  webcamOverlay: document.getElementById("webcam-overlay"),
  webcamMsg: document.getElementById("webcam-message"),
  reportStart: document.getElementById("report-start"),
  reportEnd: document.getElementById("report-end"),
  reportStudentIds: document.getElementById("report-student-ids"),
  btnGenerateReport: document.getElementById("btn-generate-report"),
  downloadLink: document.getElementById("download-link"),
  btnEmailReport: document.getElementById("btn-email-report"),
  emailTo: document.getElementById("email-to"),
  emailSubject: document.getElementById("email-subject"),
  reportMsg: document.getElementById("report-message"),
};

let mediaStream = null;
let selectedStudentId = null; // DB id

// Utilities
function setStatus(text, ok) {
  els.apiStatus.textContent = text;
  els.apiStatus.classList.toggle("ok", !!ok);
  els.apiStatus.classList.toggle("error", ok === false);
}

function setMsg(el, text, type) {
  el.textContent = text || "";
  el.classList.remove("success", "error");
  if (type) {
    el.classList.add(type);
  }
}

async function api(path, options = {}) {
  const res = await fetch(API_BASE + path, {
    headers: {
      "Content-Type": options.body instanceof FormData ? undefined : "application/json",
      ...(options.headers || {}),
    },
    ...options,
  });
  const contentType = res.headers.get("content-type") || "";
  let data = null;
  if (contentType.includes("application/json")) {
    data = await res.json();
  } else {
    data = await res.text();
  }
  if (!res.ok) {
    const msg = data && data.detail ? data.detail : res.statusText;
    throw new Error(msg || "Request failed");
  }
  return data;
}

// Time in footer
setInterval(() => {
  if (els.now) {
    els.now.textContent = new Date().toLocaleString();
  }
}, 1000);

// Initial health check
(async () => {
  try {
    setStatus("API: checking…");
    await api("/health");
    setStatus("API: online", true);
  } catch (e) {
    setStatus("API: offline (" + e.message + ")", false);
  }
})();

// Students
async function loadStudents() {
  try {
    const students = await api("/students");
    els.studentsBody.innerHTML = "";
    students.forEach((s) => {
      const tr = document.createElement("tr");
      const hasFace = s.has_face_encoding;
      tr.innerHTML = `
        <td>${s.id}</td>
        <td>${s.student_id}</td>
        <td>${s.name}</td>
        <td>${s.course ?? ""}</td>
        <td>
          <span class="pill ${hasFace ? "pill-ok" : "pill-warn"}">
            ${hasFace ? "Registered" : "Missing"}
          </span>
        </td>
        <td>
          <button class="btn ghost btn-select" data-id="${s.id}" data-name="${s.name}">
            Select
          </button>
        </td>
      `;
      els.studentsBody.appendChild(tr);
    });
  } catch (e) {
    console.error(e);
  }
}

els.refreshStudents.addEventListener("click", loadStudents);

els.studentsBody.addEventListener("click", (e) => {
  const btn = e.target.closest(".btn-select");
  if (!btn) return;
  selectedStudentId = btn.dataset.id;
  const name = btn.dataset.name;
  els.selectedStudentLabel.textContent = `#${selectedStudentId} · ${name}`;
  els.selectedStudentLabel.classList.remove("pill-muted");
  els.selectedStudentLabel.classList.add("pill-ok");
  els.captureRegister.disabled = !mediaStream;
});

els.studentForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  setMsg(els.studentFormMsg, "");
  try {
    const payload = {
      student_id: els.studentId.value.trim(),
      name: els.studentName.value.trim(),
      email: els.studentEmail.value.trim() || null,
      course: els.studentCourse.value.trim() || null,
    };
    if (!payload.student_id || !payload.name) {
      setMsg(els.studentFormMsg, "Roll and name are required.", "error");
      return;
    }
    const student = await api("/students", {
      method: "POST",
      body: JSON.stringify(payload),
    });
    setMsg(
      els.studentFormMsg,
      "Student created with DB ID " + student.id,
      "success"
    );
    els.studentForm.reset();
    loadStudents();
  } catch (err) {
    setMsg(els.studentFormMsg, err.message, "error");
  }
});

// Webcam
async function startCamera() {
  if (mediaStream) return;
  try {
    mediaStream = await navigator.mediaDevices.getUserMedia({ video: true });
    els.video.srcObject = mediaStream;
    els.webcamOverlay.classList.add("hidden");
    els.captureRegister.disabled = !selectedStudentId;
    els.captureRecognize.disabled = false;
  } catch (e) {
    setMsg(
      els.webcamMsg,
      "Could not access camera: " + e.message,
      "error"
    );
  }
}

function stopCamera() {
  if (mediaStream) {
    mediaStream.getTracks().forEach((t) => t.stop());
    mediaStream = null;
  }
  els.video.srcObject = null;
  els.webcamOverlay.classList.remove("hidden");
  els.captureRegister.disabled = true;
  els.captureRecognize.disabled = true;
}

async function captureImageBlob() {
  if (!mediaStream || els.video.videoWidth === 0) {
    throw new Error("Camera not ready. Click “Start camera” first.");
  }
  const canvas = els.canvas;
  canvas.width = els.video.videoWidth;
  canvas.height = els.video.videoHeight;
  const ctx = canvas.getContext("2d");
  ctx.drawImage(els.video, 0, 0, canvas.width, canvas.height);
  return new Promise((resolve) =>
    canvas.toBlob((blob) => resolve(blob), "image/jpeg", 0.9)
  );
}

els.startCamera.addEventListener("click", startCamera);
els.stopCamera.addEventListener("click", stopCamera);

els.captureRegister.addEventListener("click", async () => {
  setMsg(els.webcamMsg, "");
  if (!selectedStudentId) {
    setMsg(els.webcamMsg, "Select a student first.", "error");
    return;
  }
  try {
    const blob = await captureImageBlob();
    const formData = new FormData();
    formData.append("image", blob, "face.jpg");
    const data = await api(`/face/register/${selectedStudentId}`, {
      method: "POST",
      body: formData,
    });
    setMsg(
      els.webcamMsg,
      data.message || "Face registered successfully.",
      "success"
    );
    loadStudents();
  } catch (err) {
    setMsg(els.webcamMsg, err.message, "error");
  }
});

els.captureRecognize.addEventListener("click", async () => {
  setMsg(els.webcamMsg, "");
  try {
    const blob = await captureImageBlob();
    const formData = new FormData();
    formData.append("image", blob, "frame.jpg");
    const data = await api(`/face/recognize?mark_attendance=true`, {
      method: "POST",
      body: formData,
    });
    if (!data.success) {
      setMsg(
        els.webcamMsg,
        data.message || "Face not recognized or no face found.",
        "error"
      );
    } else {
      const name = data.student ? data.student.name : "Unknown";
      setMsg(
        els.webcamMsg,
        `Recognized: ${name}. Attendance marked: ${
          data.attendance_marked ? "yes" : "no"
        }.`,
        "success"
      );
      loadStudents();
    }
  } catch (err) {
    setMsg(els.webcamMsg, err.message, "error");
  }
});

// Reports
function getReportPayload() {
  const start = els.reportStart.value;
  const end = els.reportEnd.value;
  if (!start || !end) {
    throw new Error("Start and end date are required.");
  }
  const idsRaw = els.reportStudentIds.value.trim();
  let ids = null;
  if (idsRaw) {
    ids = idsRaw
      .split(",")
      .map((s) => s.trim())
      .filter(Boolean)
      .map((s) => parseInt(s, 10))
      .filter((n) => !Number.isNaN(n));
  }
  return {
    start_date: start,
    end_date: end,
    student_ids: ids && ids.length ? ids : null,
  };
}

els.btnGenerateReport.addEventListener("click", async () => {
  setMsg(els.reportMsg, "");
  els.downloadLink.classList.add("hidden");
  try {
    const payload = getReportPayload();
    const data = await api("/reports/generate", {
      method: "POST",
      body: JSON.stringify(payload),
    });
    setMsg(els.reportMsg, data.message || "Report generated.", "success");
    if (data.download_url) {
      els.downloadLink.href = API_BASE + data.download_url;
      els.downloadLink.classList.remove("hidden");
    }
  } catch (err) {
    setMsg(els.reportMsg, err.message, "error");
  }
});

els.btnEmailReport.addEventListener("click", async () => {
  setMsg(els.reportMsg, "");
  try {
    const payload = getReportPayload();
    const toEmail = els.emailTo.value.trim();
    const subject = els.emailSubject.value.trim();
    if (!toEmail) {
      throw new Error("To email is required to send report.");
    }
    payload.to_email = toEmail;
    if (subject) payload.subject = subject;
    const data = await api("/email/send-report", {
      method: "POST",
      body: JSON.stringify(payload),
    });
    setMsg(els.reportMsg, data.message || "Report emailed.", "success");
  } catch (err) {
    setMsg(els.reportMsg, err.message, "error");
  }
});

// Defaults for date inputs: today
const today = new Date().toISOString().slice(0, 10);
els.reportStart.value = today;
els.reportEnd.value = today;

// Initial data load
loadStudents();

