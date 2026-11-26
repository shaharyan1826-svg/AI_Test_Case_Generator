document.addEventListener("DOMContentLoaded", () => {
  const sampleSelect = document.getElementById("sampleSelect");
  const moduleNameInput = document.getElementById("moduleName");
  const frameworkSelect = document.getElementById("frameworkSelect");
  const sourceCodeArea = document.getElementById("sourceCode");
  const generatedOutput = document.getElementById("generatedOutput");
  const consoleOutput = document.getElementById("consoleOutput");
  const analysisBody = document.getElementById("analysisBody");
  const generateBtn = document.getElementById("generateBtn");
  const clearBtn = document.getElementById("clearBtn");
  const copyBtn = document.getElementById("copyBtn");
  const downloadBtn = document.getElementById("downloadBtn");

  let latestTestCode = "";

  async function loadSample(name) {
    try {
      const res = await fetch(`/api/sample/${name}`);
      const data = await res.json();
      if (data.success) {
        sourceCodeArea.value = data.code;
        moduleNameInput.value = data.module_name;
      }
    } catch (err) {
      console.error("Failed to load sample:", err);
    }
  }

  sampleSelect.addEventListener("change", (e) => loadSample(e.target.value));
  clearBtn.addEventListener("click", () => (sourceCodeArea.value = ""));

  copyBtn.addEventListener("click", async () => {
    if (!latestTestCode) return;
    await navigator.clipboard.writeText(latestTestCode);
    copyBtn.textContent = "Copied!";
    setTimeout(() => (copyBtn.textContent = "Copy Code"), 1500);
  });

  downloadBtn.addEventListener("click", () => {
    if (!latestTestCode) return;
    const mod = moduleNameInput.value.trim() || "module";
    const blob = new Blob([latestTestCode], { type: "text/x-python" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `test_${mod}.py`;
    a.click();
    URL.revokeObjectURL(url);
  });

  generateBtn.addEventListener("click", async () => {
    generateBtn.disabled = true;
    generateBtn.textContent = "Analyzing AST & Generating...";

    const payload = {
      source_code: sourceCodeArea.value,
      module_name: moduleNameInput.value,
      framework: frameworkSelect.value,
      edge_cases: document.getElementById("optEdge").checked,
      boundary_tests: document.getElementById("optBoundary").checked,
      error_tests: document.getElementById("optError").checked,
      parametrized: document.getElementById("optParam").checked,
      mock_tests: document.getElementById("optMock").checked,
      run_execution: document.getElementById("optExec").checked,
    };

    try {
      const res = await fetch("/api/generate", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const data = await res.json();

      if (!data.success) {
        generatedOutput.textContent = `# Error: ${data.error}`;
        consoleOutput.textContent = data.error;
        document.getElementById("statExec").textContent = "Error";
        return;
      }

      latestTestCode = data.test_code;
      generatedOutput.textContent = data.test_code;

      document.getElementById("statFuncs").textContent = data.functions_analyzed;
      document.getElementById("statTests").textContent = data.tests_generated;
      document.getElementById("statCov").textContent = `${data.coverage.overall_coverage_pct}%`;

      if (data.execution) {
        document.getElementById("statExec").textContent = data.execution.passed ? "PASSED" : "ISSUES";
        consoleOutput.textContent = data.execution.stdout || data.execution.stderr || "Executed.";
      } else {
        document.getElementById("statExec").textContent = "Generated";
        consoleOutput.textContent = data.text_report;
      }

      analysisBody.innerHTML = "";
      data.functions.forEach((fn, i) => {
        const covItem = data.coverage.function_breakdown[i] || { estimated_coverage: 0 };
        const paramsStr = fn.params.length
          ? fn.params.map((p) => `${p.name}: <b>${p.inferred_type}</b>`).join(", ")
          : "<i>None</i>";
        const ml = fn.ml_prediction;
        const extras = [...(fn.raises || []), ...(fn.calls || [])].join(", ") || "Pure function";

        const tr = document.createElement("tr");
        tr.innerHTML = `
          <td><code>${fn.name}()</code></td>
          <td>${paramsStr}</td>
          <td><span class="badge">${ml.category}</span> (${Math.round(ml.confidence * 100)}%)</td>
          <td>${fn.complexity}</td>
          <td>${extras}</td>
          <td><strong>${covItem.estimated_coverage}%</strong></td>
        `;
        analysisBody.appendChild(tr);
      });
    } catch (err) {
      generatedOutput.textContent = `# Request failed: ${err.message}`;
    } finally {
      generateBtn.disabled = false;
      generateBtn.textContent = "Generate Test Suite";
    }
  });

  loadSample("math_utils").then(() => generateBtn.click());
});
