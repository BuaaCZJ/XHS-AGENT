const researchForm = document.querySelector("#research-form");
const scriptForm = document.querySelector("#script-form");
const bookInput = document.querySelector("#book-name");
const scriptBookInput = document.querySelector("#script-book-name");
const painPointsInput = document.querySelector("#pain-points");
const openingTypeInput = document.querySelector("#opening-type");
const coreIdeasInput = document.querySelector("#core-ideas");
const practiceMethodsInput = document.querySelector("#practice-methods");
const researchButton = document.querySelector("#research-button");
const scriptButton = document.querySelector("#script-button");
const statusEl = document.querySelector("#status");
const researchOutput = document.querySelector("#research-output");
const planningOutput = document.querySelector("#planning-output");
const scriptOutput = document.querySelector("#script-output");
const packagingOutput = document.querySelector("#packaging-output");

function setResearchLoading(isLoading) {
  researchButton.disabled = isLoading;
  researchButton.textContent = isLoading ? "查询中" : "查询";
}

function setScriptLoading(isLoading) {
  scriptButton.disabled = isLoading;
  scriptButton.textContent = isLoading ? "生成中" : "生成文案";
}

researchForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const bookName = bookInput.value.trim();
  if (!bookName) {
    statusEl.textContent = "请输入书名。";
    bookInput.focus();
    return;
  }

  setResearchLoading(true);
  statusEl.textContent = "Agent 1 正在独立整理书籍核心内容。";
  researchOutput.textContent = "Agent 1 正在整理书籍核心内容...";

  try {
    const response = await fetch("/api/research", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ book_name: bookName }),
    });
    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.error || "生成失败。");
    }
    researchOutput.textContent = data.research;
    statusEl.textContent = "书籍核心内容已生成。";
  } catch (error) {
    researchOutput.textContent = "未生成。";
    statusEl.textContent = error.message;
  } finally {
    setResearchLoading(false);
  }
});

scriptForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const payload = {
    book_name: scriptBookInput.value.trim(),
    pain_points: painPointsInput.value.trim(),
    opening_type: openingTypeInput.value.trim(),
    core_ideas: coreIdeasInput.value.trim(),
    practice_methods: practiceMethodsInput.value.trim(),
  };
  const requiredFields = [
    [payload.book_name, scriptBookInput, "请输入书名。"],
    [payload.pain_points, painPointsInput, "请输入用户痛点。"],
    [payload.opening_type, openingTypeInput, "请选择开头类型。"],
    [payload.core_ideas, coreIdeasInput, "请输入书籍核心观点。"],
    [payload.practice_methods, practiceMethodsInput, "请输入实践方法。"],
  ];
  for (const [value, input, message] of requiredFields) {
    if (!value) {
      statusEl.textContent = message;
      input.focus();
      return;
    }
  }

  setScriptLoading(true);
  statusEl.textContent = "三个文案 agent 正在依次运行：规划、口播稿、标题封面。";
  planningOutput.textContent = "Agent 1 正在整理内容规划...";
  scriptOutput.textContent = "Agent 2 等待内容规划后生成口播稿...";
  packagingOutput.textContent = "Agent 3 等待口播稿后生成标题与封面文案...";

  try {
    const response = await fetch("/api/script", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.error || "生成失败。");
    }
    planningOutput.textContent = data.planning;
    scriptOutput.textContent = data.script;
    packagingOutput.textContent = data.packaging;
    statusEl.textContent = "内容规划、口播稿、标题封面已生成。";
  } catch (error) {
    planningOutput.textContent = "未生成。";
    scriptOutput.textContent = "未生成。";
    packagingOutput.textContent = "未生成。";
    statusEl.textContent = error.message;
  } finally {
    setScriptLoading(false);
  }
});
