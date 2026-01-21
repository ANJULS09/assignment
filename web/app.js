const $ = (id) => document.getElementById(id);

function setStatus(text) {
  $("status").textContent = text || "";
}

async function runQuery() {
  const query = $("query").value.trim();
  const answerEl = $("answer");

  if (!query) {
    setStatus("Please enter a question.");
    return;
  }

  $("runBtn").disabled = true;
  answerEl.textContent = "";
  setStatus("Thinking...");

  try {
    const res = await fetch("/api/query", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ query, include_flow: false, user_id: "web" }),
    });

    const data = await res.json();
    if (!res.ok) {
      throw new Error(data?.error || "Request failed");
    }

    if (data.answer) {
      // Format the answer nicely
      let formattedAnswer = data.answer
        .replace(/\n\n+/g, '\n\n')
        .trim();
      
      answerEl.textContent = formattedAnswer;
      setStatus("");
    } else {
      answerEl.textContent = "I couldn't generate an answer. Please try again.";
      setStatus("");
    }
  } catch (e) {
    answerEl.textContent = `Error: ${e.message}`;
    setStatus("");
  } finally {
    $("runBtn").disabled = false;
  }
}

$("runBtn").addEventListener("click", runQuery);
$("query").addEventListener("keydown", (e) => {
  if ((e.ctrlKey || e.metaKey) && e.key === "Enter") {
    e.preventDefault();
    runQuery();
  }
});


