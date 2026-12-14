{
  const $ = (id) => document.getElementById(id);
  let mode = "file";

  document.querySelectorAll(".tab").forEach((t) =>
    t.addEventListener("click", () => {
      mode = t.dataset.mode;
      document.querySelectorAll(".tab").forEach((x) => x.classList.toggle("on", x === t));
      $("drop").hidden = mode !== "file";
      $("resumeText").hidden = mode !== "text";
    })
  );

  $("file").addEventListener("change", () => {
    const f = $("file").files[0];
    $("fileLabel").textContent = f ? `${f.name} (${Math.round(f.size / 1024)} KB)` : "Choose a PDF, DOCX or TXT (max 5 MB)";
  });

  const fill = (id, items) => {
    const ul = $(id);
    ul.replaceChildren(...items.map((s) => Object.assign(document.createElement("li"), { textContent: s })));
  };

  $("form").addEventListener("submit", async (e) => {
    e.preventDefault();
    $("error").textContent = "";
    const job = $("job").value.trim();
    let req;
    if (mode === "file") {
      const f = $("file").files[0];
      if (!f) return ($("error").textContent = "Choose a resume file first.");
      const fd = new FormData();
      fd.append("resume", f);
      fd.append("job", job);
      req = fetch("/api/match/file", { method: "POST", body: fd });
    } else {
      req = fetch("/api/match", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ resume: $("resumeText").value, job }),
      });
    }
    $("go").disabled = true;
    $("go").textContent = "Checking…";
    try {
      const res = await req;
      const data = await res.json();
      if (!res.ok) {
        const d = data.detail;
        throw new Error(Array.isArray(d) ? "Resume and job description each need at least 20 characters." : d);
      }
      $("score").textContent = data.score;
      $("ring").style.setProperty("--p", data.score);
      $("verdict").textContent = data.verdict;
      $("coverage").textContent = `${data.skill_coverage}%`;
      $("similarity").textContent = `${data.text_similarity}%`;
      ["matched_required", "missing_required", "matched_optional", "missing_optional", "extra_skills", "suggestions"].forEach(
        (k) => fill(k, data[k])
      );
      $("result").hidden = false;
      $("result").scrollIntoView({ behavior: "smooth" });
    } catch (err) {
      $("error").textContent = err.message || "Something went wrong.";
    } finally {
      $("go").disabled = false;
      $("go").textContent = "Check match";
    }
  });
}
