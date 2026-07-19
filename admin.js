import { createClient } from "https://cdn.jsdelivr.net/npm/@supabase/supabase-js/+esm";
import { SUPABASE_URL, SUPABASE_ANON_KEY, BACKEND_URL } from "./config.js";

const LOCAL_BACKEND = BACKEND_URL;

const supabase = createClient(SUPABASE_URL, SUPABASE_ANON_KEY);

async function loadJobs() {
  const adminList = document.getElementById("adminList");
  adminList.innerHTML = "Loading jobs...";

  try {
    const { data, error } = await supabase
      .from("uploads")
      .select("*")
      .order("created_at", { ascending: false });

    if (error) {
      console.log(error);
      adminList.innerHTML = "Error loading jobs.";
      return;
    }

    if (!data || data.length === 0) {
      adminList.innerHTML = "<p>No jobs found.</p>";
      return;
    }

    adminList.innerHTML = "";

    data.forEach((job) => {
      const jobCard = document.createElement("div");
      jobCard.className = "job-card";

      jobCard.innerHTML = `
        <p><strong>Job ID:</strong> ${job.id}</p>
        <p><strong>Name:</strong> ${job.name}</p>
        <p><strong>File:</strong> ${job.file_name}</p>
        <p><strong>Status:</strong> ${job.status}</p>
        <p><strong>Uploaded:</strong> ${new Date(job.created_at).toLocaleString()}</p>
        <p><a href="${job.input_file_url}" target="_blank">Open Uploaded Video</a></p>

        <button type="button" class="start-btn">
  Start Process
</button>

        <div id="adminStatus-${job.id}" class="small-status"></div>
      `;

            adminList.appendChild(jobCard);

      jobCard.querySelector(".start-btn").addEventListener("click", function (event) {
        event.preventDefault();
        event.stopPropagation();
        startProcess(job.id, job.input_file_url);
      });
    });

  } catch (error) {
    console.error(error);
    adminList.innerHTML = "Error loading jobs.";
  }
}

async function startProcess(jobId, videoUrl) {
  if (!videoUrl.includes("/video/upload/")) {
    alert("This is not a video job. Please process only MP4/video uploads.");
    return false;
  }

  const statusBox = document.getElementById(`adminStatus-${jobId}`);
  statusBox.innerText = "Processing started. Please wait. Do not refresh page.";

  try {
    const response = await fetch(`${LOCAL_BACKEND}/process-video`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify({
        video_url: videoUrl
      })
    });

    const result = await response.json();

    if (!response.ok || result.error) {
      statusBox.innerText = "Processing failed: " + result.error;
      return false;
    }

    statusBox.innerHTML = `
      Processing completed.<br>
      Frames: ${result.frames}<br>
      Package created:<br>
      ${result.package}
    `;

    await supabase
      .from("uploads")
      .update({
        status: "processing"
      })
      .eq("id", jobId);

    return false;

  } catch (error) {
    console.error(error);
    statusBox.innerText = "Error connecting to local backend.";
    return false;
  }
}

window.loadJobs = loadJobs;
window.startProcess = startProcess;

loadJobs();