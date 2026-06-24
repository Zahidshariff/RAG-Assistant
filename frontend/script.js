function toggleTheme(){

    document.body.classList.toggle("dark");

    if(document.body.classList.contains("dark")){
        localStorage.setItem("theme","dark");
    }else{
        localStorage.setItem("theme","light");
    }
}

window.onload = () => {

    const theme =
    localStorage.getItem("theme");

    if(theme === "dark"){
        document.body.classList.add("dark");
    }
}

async function uploadPDF(){

    const fileInput =
    document.getElementById("pdfFile");

    if(fileInput.files.length === 0){
        alert("Select PDF first");
        return;
    }

    const formData =
    new FormData();

    for(let i=0;i<fileInput.files.length;i++){

        formData.append(
            "pdf",
            fileInput.files[i]
        );
    }

    const response =
    await fetch(
        "http://localhost:8000/upload",
        {
            method:"POST",
            body:formData
        }
    );

    const data =
    await response.json();

    alert(data.message);
}

async function askQuestion(){

    const question =
    document.getElementById("question").value;

    const response =
    await fetch(
        "http://localhost:8000/ask",
        {
            method:"POST",
            headers:{
                "Content-Type":"application/json"
            },
            body:JSON.stringify({
                question
            })
        }
    );

    const data =
    await response.json();

    const chatBox =
    document.getElementById("chat-box");

    chatBox.innerHTML += `
    <div class="user">
        <div class="bubble">
            ${question}
        </div>
    </div>

    <div class="ai">
        <div class="bubble">
            ${data.answer}
            <br><br>
            <small>
                Source: ${data.source || "Unknown"}
            </small>
        </div>
    </div>
    `;

    document.getElementById("question").value = "";

    chatBox.scrollTop =
    chatBox.scrollHeight;
}
async function toggleHistory(){

    const panel =
    document.getElementById("historyPanel");

    panel.classList.toggle("show");

    if(panel.classList.contains("show")){

        loadHistory();
        loadFiles();
    }
}

async function loadHistory(){

    const response =
    await fetch(
        "http://localhost:8000/history"
    );

    const data =
    await response.json();

    let html = "";

    data.forEach(chat => {

        html += `
        <div class="history-card">

            <div class="history-q">
                ❓ ${chat.question}
            </div>

            <div class="history-a">
                💡 ${chat.answer}
            </div>

            <div class="history-source">
                📄 ${chat.source}
            </div>

            <div class="history-time">
                🕒 ${chat.time}
            </div>

        </div>
        `;
    });

    document.getElementById(
        "historyList"
    ).innerHTML = html;
}
async function loadFiles(){

    const response =
    await fetch(
        "http://localhost:8000/files"
    );

    const data =
    await response.json();

    let html = "";

    data.forEach(file => {

        html += `
        <div class="pdf-item">
            📄 ${file}
        </div>
        `;
    });

    document.getElementById(
        "pdfList"
    ).innerHTML = html;
}
async function clearHistory(){

    const confirmDelete = confirm(
        "Delete all history and uploaded PDFs?"
    );

    if(!confirmDelete){
        return;
    }

    const response = await fetch(
        "http://localhost:8000/clear_history",
        {
            method:"DELETE"
        }
    );

    const data = await response.json();

    alert(data.message);

    // Clear history UI
    document.getElementById(
        "historyList"
    ).innerHTML = "";

    // Clear PDF UI
    document.getElementById(
        "pdfList"
    ).innerHTML = "";

    // Clear chat area
    document.getElementById(
        "chat-box"
    ).innerHTML = "";

    // Reload files from backend
    loadFiles();
}