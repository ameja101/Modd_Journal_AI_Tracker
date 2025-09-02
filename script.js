const form = document.getElementById("journalForm");
const chartCtx = document.getElementById("moodChart").getContext("2d");
let moodChart;

// Handle form submission
form.addEventListener("submit", async (e) => {
  e.preventDefault();
  const entry = document.getElementById("entry").value;

  const response = await fetch("http://127.0.0.1:5000/analyze", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ entry }),
  });

  const data = await response.json();
  alert(`Detected Mood: ${data.mood} (${data.score}%)`);

  updateChart(data.mood, data.score);
  form.reset();
});

// Update chart
function updateChart(mood, score) {
  if (!moodChart) {
    moodChart = new Chart(chartCtx, {
      type: "bar",
      data: {
        labels: [mood],
        datasets: [{
          label: "Mood Score (%)",
          data: [score],
          backgroundColor: "rgba(75, 192, 192, 0.6)"
        }]
      }
    });
  } else {
    moodChart.data.labels.push(mood);
    moodChart.data.datasets[0].data.push(score);
    moodChart.update();
  }

async function fetchUser() {
  try {
    const response = await fetch("http://127.0.0.1:5000/user");
    if (!response.ok) throw new Error("Not logged in");
    const user = await response.json();
    gateFeatures(user.plan);
  } catch (error) {
    console.error(error);
    gateFeatures("free");
  }
}

function gateFeatures(plan) {
  const pdfButton = document.getElementById("pdfExport");
  const historySection = document.getElementById("unlimitedHistory");
  const alertsSection = document.getElementById("trendAlerts");
  const csvButton = document.getElementById("csvDownload");

  if (plan === "pro") {
    pdfButton.style.display = "inline-block";
    historySection.style.display = "block";
    alertsSection.style.display = "block";
    csvButton.style.display = "inline-block";
  } else {
    pdfButton.style.display = "none";
    historySection.style.display = "none";
    alertsSection.style.display = "none";
    csvButton.style.display = "none";
  }
}

// Fetch user data when page loads
window.onload = fetchUser;

}
