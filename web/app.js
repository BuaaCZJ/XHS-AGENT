const form = document.querySelector("#generate-form");
const bookInput = document.querySelector("#book-name");
const button = document.querySelector("#submit-button");
const statusEl = document.querySelector("#status");
const researchOutput = document.querySelector("#research-output");
const scriptOutput = document.querySelector("#script-output");

function setLoading(isLoading) {
  button.disabled = isLoading;
  button.textContent = isLoading ? "生成中" : "生成";
  statusEl.textContent = isLoading ? "两个 agent 正在串联运行，请稍等。" : "";
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const bookName = bookInput.value.trim();
  if (!bookName) {
    statusEl.textContent = "请输入书名。";
    bookInput.focus();
    return;
  }

  setLoading(true);
  researchOutput.textContent = "Agent 1 正在整理书籍核心内容...";
  scriptOutput.textContent = "Agent 2 等待上游结果...";

  try {
    const response = await fetch("/api/generate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ book_name: bookName }),
    });
    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.error || "生成失败。");
    }
    researchOutput.textContent = data.research;
    scriptOutput.textContent = data.script;
    statusEl.textContent = "生成完成。";
  } catch (error) {
    researchOutput.textContent = "未生成。";
    scriptOutput.textContent = "未生成。";
    statusEl.textContent = error.message;
  } finally {
    setLoading(false);
  }
});
