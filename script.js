import { createClient } from "https://cdn.jsdelivr.net/npm/@supabase/supabase-js/+esm";
import { CONFIG, BACKEND_URL } from "./config.js";

const supabase = createClient(CONFIG.SUPABASE_URL, CONFIG.SUPABASE_ANON_KEY);

const CLOUD_NAME = CONFIG.CLOUDINARY_CLOUD_NAME;
const UPLOAD_PRESET = CONFIG.CLOUDINARY_UPLOAD_PRESET;

async function uploadFile() {
  const name = document.getElementById("uploadName").value.trim();
  const password = document.getElementById("uploadPassword").value.trim();
  const fileInput = document.getElementById("fileInput");
  const file = fileInput.files[0];
  const uploadStatus = document.getElementById("uploadStatus");

  if (!name || !password || !file) {
    uploadStatus.innerText = "Please fill all fields and choose a file.";
    return;
  }

  uploadStatus.innerText = "Uploading file to Cloudinary...";

  try {
    const formData = new FormData();
    formData.append("file", file);
    formData.append("upload_preset", UPLOAD_PRESET);

    const response = await fetch(
      `https://api.cloudinary.com/v1_1/${CLOUD_NAME}/auto/upload`,
      {
        method: "POST",
        body: formData
      }
    );

    const cloudinaryData = await response.json();

    if (!cloudinaryData.secure_url) {
      uploadStatus.innerText = "Cloudinary upload failed.";
      console.log(cloudinaryData);
      return;
    }
    
    //await uploadToLocalBackend(file);

    const { error } = await supabase.from("uploads").insert([
      {
        name: name,
        password: password,
        file_name: file.name,
        input_file_url: cloudinaryData.secure_url,
        status: "pending"
      }
    ]);

    if (error) {
  uploadStatus.innerText = "Supabase insert failed.";
  console.log("SUPABASE ERROR:", error);
  alert(JSON.stringify(error));
  return;
}

    uploadStatus.innerHTML = `
      Upload successful.<br>
      Status: pending
    `;

    document.getElementById("uploadName").value = "";
    document.getElementById("uploadPassword").value = "";
    document.getElementById("fileInput").value = "";
  } catch (err) {
    console.error(err);
    uploadStatus.innerText = "Error uploading file.";
  }
}

async function checkStatus() {
  const name = document.getElementById("checkName").value.trim();
  const password = document.getElementById("checkPassword").value.trim();
  const statusResult = document.getElementById("statusResult");

  if (!name || !password) {
    statusResult.innerText = "Please enter name and password.";
    return;
  }

  const { data, error } = await supabase
    .from("uploads")
    .select("*")
    .eq("name", name)
    .eq("password", password)
    .order("created_at", { ascending: false })
    .limit(1);

  if (error) {
    statusResult.innerText = "Error checking status.";
    console.log(error);
    return;
  }

  if (!data || data.length === 0) {
    statusResult.innerText = "No record found.";
    return;
  }

  const record = data[0];

  let resultLink = "Not ready yet";
  if (record.result_file_url) {
    resultLink = `<a href="${record.result_file_url}" target="_blank">Download Result</a>`;
  }

  statusResult.innerHTML = `
    <p><strong>Name:</strong> ${record.name}</p>
    <p><strong>File:</strong> ${record.file_name}</p>
    <p><strong>Status:</strong> ${record.status}</p>
    <p><strong>Uploaded At:</strong> ${new Date(record.created_at).toLocaleString()}</p>
    <p><strong>Result:</strong> ${resultLink}</p>
  `;
}

const LOCAL_BACKEND = BACKEND_URL;

async function uploadToLocalBackend(file) {
  const formData = new FormData();
  formData.append("video", file);

  const response = await fetch(`${LOCAL_BACKEND}/upload`, {
    method: "POST",
    body: formData
  });

  const data = await response.json();
  console.log("Local backend upload:", data);

  return data;
}

window.uploadFile = uploadFile;
window.checkStatus = checkStatus;